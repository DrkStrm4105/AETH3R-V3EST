package expo.modules.localpdf

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.ParcelFileDescriptor
import android.os.Handler
import android.os.Looper
import android.widget.ImageView
import expo.modules.kotlin.AppContext
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition
import expo.modules.kotlin.viewevent.EventDispatcher
import expo.modules.kotlin.views.ExpoView
import java.io.File
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlin.math.max
import kotlin.math.roundToInt

class LocalPdfModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("LocalPdf")
    View(LocalPdfView::class) {
      Events("onResult")
      Prop("uri") { view: LocalPdfView, uri: String -> view.uri = uri }
      Prop("page") { view: LocalPdfView, page: Int -> view.page = page }
      OnViewDidUpdateProps { view: LocalPdfView -> view.render() }
      OnViewDestroys { view: LocalPdfView -> view.dispose() }
    }
  }
}

/** One page at a time; no base64, network, temporary files or open document retained. */
class LocalPdfView(context: Context, appContext: AppContext) : ExpoView(context, appContext) {
  override val shouldUseAndroidLayout = true
  val onResult by EventDispatcher()
  var uri = ""
  var page = 0
  private val image = ImageView(context).apply {
    scaleType = ImageView.ScaleType.FIT_CENTER
    setBackgroundColor(Color.WHITE)
  }
  private val generation = AtomicInteger()
  private val main = Handler(Looper.getMainLooper())
  private var bitmap: Bitmap? = null
  private var executor = newExecutor()

  init { addView(image, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT)) }

  private fun newExecutor() = ThreadPoolExecutor(1, 1, 0L, TimeUnit.MILLISECONDS, LinkedBlockingQueue<Runnable>())

  override fun onAttachedToWindow() {
    super.onAttachedToWindow()
    if (executor.isShutdown) executor = newExecutor()
    render()
  }

  override fun onDetachedFromWindow() {
    dispose()
    super.onDetachedFromWindow()
  }

  fun dispose() {
    generation.incrementAndGet()
    executor.queue.clear()
    executor.shutdown()
    image.setImageDrawable(null)
    bitmap?.recycle()
    bitmap = null
  }

  fun render() {
    if (uri.isEmpty() || executor.isShutdown) return
    val ticket = generation.incrementAndGet()
    val source = uri
    val index = page
    executor.queue.clear()
    executor.execute {
      var result: Bitmap? = null
      try {
        val parsed = Uri.parse(source)
        require(parsed.scheme == "file") { "Solo se admiten archivos PDF locales." }
        val file = File(requireNotNull(parsed.path))
        require(file.isFile && file.length() in 1..(256L * 1024 * 1024)) {
          "El PDF está vacío, no existe o supera el límite de 256 MB."
        }
        var count = 0
        ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY).use { descriptor ->
          PdfRenderer(descriptor).use { renderer ->
            count = renderer.pageCount
            require(index in 0 until count) { "El PDF no contiene esta página." }
            renderer.openPage(index).use { pdfPage ->
              // At most 1536² pixels (~9 MB), regardless of the document's dimensions.
              val scale = 1536.0 / max(pdfPage.width, pdfPage.height).coerceAtLeast(1)
              val target = Bitmap.createBitmap(
                (pdfPage.width * scale).roundToInt().coerceIn(1, 1536),
                (pdfPage.height * scale).roundToInt().coerceIn(1, 1536),
                Bitmap.Config.ARGB_8888
              )
              result = target
              target.eraseColor(Color.WHITE)
              pdfPage.render(target, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
            }
          }
        }
        val ready = result
        main.post {
          if (generation.get() != ticket) {
            ready?.recycle()
          } else {
            image.setImageBitmap(ready)
            bitmap?.recycle()
            bitmap = ready
            onResult(mapOf("pages" to count, "page" to index))
          }
        }
      } catch (error: Exception) {
        result?.recycle()
        main.post {
          if (generation.get() == ticket) {
            image.setImageDrawable(null)
            bitmap?.recycle()
            bitmap = null
            onResult(mapOf("error" to "No se pudo leer el PDF. Puede estar dañado, protegido con contraseña, sin permiso de lectura o superar 256 MB."))
          }
        }
      }
    }
  }
}
