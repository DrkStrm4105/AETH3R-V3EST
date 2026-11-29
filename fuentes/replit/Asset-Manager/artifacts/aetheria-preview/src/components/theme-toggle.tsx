import { Moon, Sun } from "lucide-react"
import { useTheme } from "./theme-provider"
import { Button } from "./ui/button"
import { useEffect, useState } from "react"

export function ThemeToggle() {
  const { theme, setTheme } = useTheme()
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) return null

  const isDark = theme === "dark" || (theme === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches)

  return (
    <Button
      variant="outline"
      size="sm"
      className="fixed top-6 right-6 md:top-8 md:right-8 z-50 rounded-full border-dashed border-accent/40 bg-accent/5 backdrop-blur-md hover:bg-accent/10 text-accent gap-2 h-9 px-4 font-serif italic shadow-sm"
      onClick={() => setTheme(isDark ? "light" : "dark")}
      data-testid="button-theme-toggle"
    >
      {isDark ? (
        <>
          <Sun className="h-4 w-4" />
          <span>Día <span className="text-xs not-italic font-sans opacity-70">(Day)</span></span>
        </>
      ) : (
        <>
          <Moon className="h-4 w-4" />
          <span>Noche <span className="text-xs not-italic font-sans opacity-70">(Night)</span></span>
        </>
      )}
    </Button>
  )
}
