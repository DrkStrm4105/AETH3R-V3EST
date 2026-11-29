import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import { Link } from "wouter";
import type { QuantumAlgorithm } from "@shared/schema";

export default function Marketplace() {
  const [selectedAlgorithm, setSelectedAlgorithm] = useState<QuantumAlgorithm | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [showSubmitForm, setShowSubmitForm] = useState(false);
  const queryClient = useQueryClient();

  const { data: algorithms = [], isLoading } = useQuery<QuantumAlgorithm[]>({
    queryKey: ["/api/algorithms", searchQuery, selectedCategory],
    queryFn: async () => {
      let url = "/api/algorithms";
      if (searchQuery) url += `?search=${encodeURIComponent(searchQuery)}`;
      else if (selectedCategory) url += `?category=${encodeURIComponent(selectedCategory)}`;
      const res = await fetch(url);
      return res.json();
    }
  });

  const { data: categories = [] } = useQuery<string[]>({
    queryKey: ["/api/categories"],
    queryFn: async () => {
      const res = await fetch("/api/categories");
      return res.json();
    }
  });

  const downloadMutation = useMutation({
    mutationFn: async (id: number) => {
      const res = await fetch(`/api/algorithms/${id}/download`, { method: "POST" });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/algorithms"] });
    }
  });

  const rateMutation = useMutation({
    mutationFn: async ({ id, rating }: { id: number; rating: number }) => {
      const res = await fetch(`/api/algorithms/${id}/rate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rating })
      });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/algorithms"] });
    }
  });

  const handleDownload = (algo: QuantumAlgorithm) => {
    downloadMutation.mutate(algo.id);
    const blob = new Blob([algo.code], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${algo.name.replace(/\s+/g, "_")}.py`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const renderStars = (rating: number, algorithmId: number) => {
    return (
      <div className="flex gap-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            data-testid={`star-rating-${algorithmId}-${star}`}
            onClick={() => rateMutation.mutate({ id: algorithmId, rating: star })}
            className={`text-lg transition-colors ${star <= rating ? "text-yellow-400" : "text-gray-600"} hover:text-yellow-300`}
          >
            ★
          </button>
        ))}
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-black text-green-400 font-mono">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute inset-0 bg-[linear-gradient(rgba(0,255,0,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(0,255,0,0.03)_1px,transparent_1px)] bg-[size:50px_50px]" />
        <div className="absolute inset-0 bg-gradient-to-b from-transparent via-black/50 to-black" />
      </div>

      <header className="relative border-b border-green-900/50 p-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link href="/" className="text-green-600 hover:text-green-400 transition-colors" data-testid="link-home">
              ← Terminal
            </Link>
            <h1 className="text-2xl font-bold text-green-400 glitch-text" data-testid="text-title">
              ⚛ QUANTUM MARKETPLACE
            </h1>
          </div>
          <button
            data-testid="button-submit-algorithm"
            onClick={() => setShowSubmitForm(true)}
            className="px-4 py-2 bg-green-900/30 border border-green-500/50 rounded hover:bg-green-900/50 transition-colors"
          >
            + Submit Algorithm
          </button>
        </div>
      </header>

      <main className="relative max-w-7xl mx-auto p-6">
        <div className="mb-6 flex flex-wrap gap-4">
          <div className="flex-1 min-w-[200px]">
            <input
              type="text"
              data-testid="input-search"
              placeholder="Search algorithms..."
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setSelectedCategory(null);
              }}
              className="w-full px-4 py-2 bg-black border border-green-700/50 rounded text-green-400 placeholder-green-700 focus:border-green-500 focus:outline-none"
            />
          </div>
          <div className="flex gap-2 flex-wrap">
            <button
              data-testid="button-category-all"
              onClick={() => {
                setSelectedCategory(null);
                setSearchQuery("");
              }}
              className={`px-3 py-2 rounded border transition-colors ${
                !selectedCategory ? "bg-green-900/50 border-green-500" : "border-green-700/50 hover:border-green-600"
              }`}
            >
              All
            </button>
            {categories.map((cat) => (
              <button
                key={cat}
                data-testid={`button-category-${cat.toLowerCase()}`}
                onClick={() => {
                  setSelectedCategory(cat);
                  setSearchQuery("");
                }}
                className={`px-3 py-2 rounded border transition-colors ${
                  selectedCategory === cat ? "bg-green-900/50 border-green-500" : "border-green-700/50 hover:border-green-600"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {isLoading ? (
          <div className="text-center py-20">
            <div className="inline-block animate-spin text-4xl">⚛</div>
            <p className="mt-4 text-green-600">Loading quantum algorithms...</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <AnimatePresence>
              {algorithms.map((algo) => (
                <motion.div
                  key={algo.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, scale: 0.9 }}
                  data-testid={`card-algorithm-${algo.id}`}
                  className="bg-black/50 border border-green-800/50 rounded-lg p-4 hover:border-green-500/50 transition-all cursor-pointer group"
                  onClick={() => setSelectedAlgorithm(algo)}
                >
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="text-lg font-bold text-green-300 group-hover:text-green-200" data-testid={`text-name-${algo.id}`}>
                      {algo.name}
                    </h3>
                    <span className="text-xs px-2 py-1 bg-green-900/30 rounded text-green-500" data-testid={`text-category-${algo.id}`}>
                      {algo.category}
                    </span>
                  </div>
                  <p className="text-sm text-green-600 mb-3 line-clamp-2" data-testid={`text-description-${algo.id}`}>
                    {algo.description}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-green-700">
                    <span data-testid={`text-qubits-${algo.id}`}>⚛ {algo.qubits} qubits</span>
                    <span data-testid={`text-complexity-${algo.id}`}>⏱ {algo.complexity}</span>
                  </div>
                  <div className="flex items-center justify-between mt-3 pt-3 border-t border-green-900/30">
                    <div className="flex items-center gap-2">
                      {renderStars(algo.rating, algo.id)}
                    </div>
                    <span className="text-xs text-green-700" data-testid={`text-downloads-${algo.id}`}>
                      ↓ {algo.downloads} downloads
                    </span>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}

        {algorithms.length === 0 && !isLoading && (
          <div className="text-center py-20 text-green-700">
            <p className="text-6xl mb-4">🔍</p>
            <p>No algorithms found matching your criteria</p>
          </div>
        )}
      </main>

      <AnimatePresence>
        {selectedAlgorithm && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/90 flex items-center justify-center p-4 z-50"
            onClick={() => setSelectedAlgorithm(null)}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-black border border-green-500/50 rounded-lg max-w-3xl w-full max-h-[90vh] overflow-y-auto"
              onClick={(e) => e.stopPropagation()}
              data-testid="modal-algorithm-detail"
            >
              <div className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h2 className="text-2xl font-bold text-green-300" data-testid="modal-text-name">
                      {selectedAlgorithm.name}
                    </h2>
                    <p className="text-sm text-green-600 mt-1">by {selectedAlgorithm.author}</p>
                  </div>
                  <button
                    data-testid="button-close-modal"
                    onClick={() => setSelectedAlgorithm(null)}
                    className="text-green-600 hover:text-green-400 text-2xl"
                  >
                    ×
                  </button>
                </div>

                <div className="grid grid-cols-3 gap-4 mb-4">
                  <div className="bg-green-900/20 rounded p-3 text-center">
                    <p className="text-xs text-green-600">Category</p>
                    <p className="text-green-400 font-bold">{selectedAlgorithm.category}</p>
                  </div>
                  <div className="bg-green-900/20 rounded p-3 text-center">
                    <p className="text-xs text-green-600">Qubits</p>
                    <p className="text-green-400 font-bold">{selectedAlgorithm.qubits}</p>
                  </div>
                  <div className="bg-green-900/20 rounded p-3 text-center">
                    <p className="text-xs text-green-600">Complexity</p>
                    <p className="text-green-400 font-bold">{selectedAlgorithm.complexity}</p>
                  </div>
                </div>

                <p className="text-green-500 mb-4" data-testid="modal-text-description">
                  {selectedAlgorithm.description}
                </p>

                <div className="mb-4">
                  <h3 className="text-sm text-green-600 mb-2">Source Code</h3>
                  <pre className="bg-green-900/10 border border-green-800/50 rounded p-4 overflow-x-auto text-sm text-green-400" data-testid="modal-text-code">
                    {selectedAlgorithm.code}
                  </pre>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    {renderStars(selectedAlgorithm.rating, selectedAlgorithm.id)}
                    <span className="text-green-700 text-sm">
                      {selectedAlgorithm.downloads} downloads
                    </span>
                  </div>
                  <button
                    data-testid="button-download"
                    onClick={() => handleDownload(selectedAlgorithm)}
                    className="px-6 py-2 bg-green-600 text-black font-bold rounded hover:bg-green-500 transition-colors"
                  >
                    ↓ Download
                  </button>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {showSubmitForm && (
          <SubmitForm onClose={() => setShowSubmitForm(false)} />
        )}
      </AnimatePresence>
    </div>
  );
}

function SubmitForm({ onClose }: { onClose: () => void }) {
  const queryClient = useQueryClient();
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    category: "",
    complexity: "",
    qubits: 2,
    code: "",
    author: ""
  });

  const submitMutation = useMutation({
    mutationFn: async (data: typeof formData) => {
      const res = await fetch("/api/algorithms", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      });
      if (!res.ok) throw new Error("Failed to submit");
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/algorithms"] });
      onClose();
    }
  });

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 bg-black/90 flex items-center justify-center p-4 z-50"
      onClick={onClose}
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        className="bg-black border border-green-500/50 rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto"
        onClick={(e) => e.stopPropagation()}
        data-testid="modal-submit-form"
      >
        <div className="p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-green-300">Submit New Algorithm</h2>
            <button onClick={onClose} className="text-green-600 hover:text-green-400 text-2xl" data-testid="button-close-submit">
              ×
            </button>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              submitMutation.mutate(formData);
            }}
            className="space-y-4"
          >
            <div>
              <label className="block text-sm text-green-600 mb-1">Algorithm Name</label>
              <input
                type="text"
                data-testid="input-algo-name"
                required
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-sm text-green-600 mb-1">Author</label>
              <input
                type="text"
                data-testid="input-algo-author"
                required
                value={formData.author}
                onChange={(e) => setFormData({ ...formData, author: e.target.value })}
                className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none"
              />
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div>
                <label className="block text-sm text-green-600 mb-1">Category</label>
                <input
                  type="text"
                  data-testid="input-algo-category"
                  required
                  placeholder="e.g. Search"
                  value={formData.category}
                  onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                  className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-sm text-green-600 mb-1">Complexity</label>
                <input
                  type="text"
                  data-testid="input-algo-complexity"
                  required
                  placeholder="e.g. O(√N)"
                  value={formData.complexity}
                  onChange={(e) => setFormData({ ...formData, complexity: e.target.value })}
                  className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-sm text-green-600 mb-1">Qubits</label>
                <input
                  type="number"
                  data-testid="input-algo-qubits"
                  required
                  min="1"
                  value={formData.qubits}
                  onChange={(e) => setFormData({ ...formData, qubits: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm text-green-600 mb-1">Description</label>
              <textarea
                data-testid="input-algo-description"
                required
                rows={3}
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none resize-none"
              />
            </div>

            <div>
              <label className="block text-sm text-green-600 mb-1">Code (Python)</label>
              <textarea
                data-testid="input-algo-code"
                required
                rows={8}
                value={formData.code}
                onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                className="w-full px-3 py-2 bg-black border border-green-700/50 rounded text-green-400 focus:border-green-500 focus:outline-none resize-none font-mono text-sm"
              />
            </div>

            <button
              type="submit"
              data-testid="button-submit-form"
              disabled={submitMutation.isPending}
              className="w-full py-3 bg-green-600 text-black font-bold rounded hover:bg-green-500 transition-colors disabled:opacity-50"
            >
              {submitMutation.isPending ? "Submitting..." : "Submit Algorithm"}
            </button>
          </form>
        </div>
      </motion.div>
    </motion.div>
  );
}
