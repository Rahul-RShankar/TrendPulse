"use client";

import { useState, useEffect } from "react";
import { fetchKeywords, fetchArticles, runPipeline, fetchSegments, publishArticle } from "@/lib/api";

interface Keyword {
  id: number;
  text: string;
  source: string;
  score: number;
  status: string;
  segment?: string;
}

interface Article {
  id: number;
  title: string;
  status: string;
  slug: string;
  published_at: string | null;
  content: string;
}

interface Segment {
  id: number;
  name: string;
  description: string;
  published_articles: { id: number; title: string; slug: string }[];
}

export default function Dashboard() {
  const [keywords, setKeywords] = useState<Keyword[]>([]);
  const [articles, setArticles] = useState<Article[]>([]);
  const [segments, setSegments] = useState<Segment[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [currentTab, setCurrentTab] = useState("Dashboard");
  const [selectedArticle, setSelectedArticle] = useState<Article | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const kws = await fetchKeywords();
      const arts = await fetchArticles();
      const segs = await fetchSegments();
      setKeywords(kws.sort((a: any, b: any) => b.id - a.id));
      setArticles(arts.sort((a: any, b: any) => b.id - a.id));
      setSegments(segs);
    } catch (err) {
      console.error("Data load failed:", err);
      // Fallback data for demo
      setKeywords([
        { id: 1, text: "NVIDIA H100 AI Chips", source: "Google Trends", score: 85.5, status: "completed", segment: "Technology" },
        { id: 2, text: "Ethereum L2 Scaling", source: "Reddit r/crypto", score: 72.1, status: "scored", segment: "Crypto" },
      ]);
      setArticles([
        {
          id: 1,
          title: "The Rise of NVIDIA H100: Why AI Hardware matters",
          status: "published",
          slug: "nvidia-h100-ai",
          published_at: "2024-03-20",
          content: "# NVIDIA H100: The Future of AI\n\nThis is a sample article about AI hardware..."
        },
      ]);
      setSegments([
        { id: 1, name: "Technology", description: "Latest in tech", published_articles: [{ id: 1, title: "NVIDIA H100", slug: "nvidia-h100-ai" }] }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleRunPipeline = async () => {
    setRunning(true);
    try {
      await runPipeline();
      await loadData(); // Full refresh
    } catch (err) {
      console.error("Pipeline failed:", err);
      alert("Pipeline finished (Check console for backend logs)");
    } finally {
      setRunning(false);
    }
  };

  const handlePublish = async (id: number) => {
    try {
      await publishArticle(id);
      await loadData();
      alert("Article published to file successfully!");
    } catch (err) {
      console.error("Publish failed:", err);
      alert("Failed to publish to file.");
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] text-zinc-200 font-sans selection:bg-purple-500/30">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 border-r border-zinc-800 bg-[#0a0a0a]/50 backdrop-blur-xl p-6 hidden md:block">
        <div className="flex items-center gap-2 mb-10">
          <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg shadow-lg shadow-purple-500/20" />
          <h1 className="text-xl font-bold tracking-tight text-white">TrendPulse</h1>
        </div>

        <nav className="space-y-1">
          {["Dashboard", "Pipelines", "Articles", "Segments", "Settings"].map((item) => (
            <button
              key={item}
              onClick={() => { setCurrentTab(item); setSelectedArticle(null); }}
              className={`w-full text-left px-4 py-2 rounded-lg text-sm transition-all ${currentTab === item ? 'bg-zinc-800 text-white' : 'hover:bg-zinc-900 text-zinc-400 hover:text-white'}`}
            >
              {item}
            </button>
          ))}
        </nav>
      </aside>

      {/* Main Content */}
      <main className="md:ml-64 p-8">
        <header className="flex justify-between items-center mb-10">
          <div>
            <h2 className="text-3xl font-semibold text-white">{selectedArticle ? "Article Reader" : currentTab}</h2>
            <p className="text-zinc-500 mt-1">
              {selectedArticle ? `Viewing: ${selectedArticle.title}` : "Discovering what the internet will search tomorrow."}
            </p>
          </div>

          {!selectedArticle && (
            <button
              onClick={handleRunPipeline}
              disabled={running}
              className="px-6 py-2.5 bg-white text-black font-medium rounded-full hover:bg-zinc-200 transition-all disabled:opacity-50 flex items-center gap-2"
            >
              {running ? "Processing..." : "Trigger Pulse"}
              <span className="w-2 h-2 bg-purple-500 rounded-full animate-pulse" />
            </button>
          )}
          {selectedArticle && (
            <button
              onClick={() => setSelectedArticle(null)}
              className="px-6 py-2.5 bg-zinc-800 text-white font-medium rounded-full hover:bg-zinc-700 transition-all flex items-center gap-2"
            >
              Back to Dashboard
            </button>
          )}
        </header>

        {selectedArticle ? (
          <div className="max-w-4xl mx-auto bg-zinc-900/30 p-10 rounded-3xl border border-zinc-800">
            <div className="prose prose-invert max-w-none">
              <pre className="whitespace-pre-wrap font-sans text-zinc-300 leading-relaxed text-lg">
                {selectedArticle.content || "No content available for this draft yet."}
              </pre>
            </div>
          </div>
        ) : (
          <>
            {currentTab === "Dashboard" && (
              <>
                <section className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
                  {[
                    { label: "Total Keywords", value: keywords.length, trend: "+12% this week" },
                    { label: "Active Articles", value: articles.length, trend: "+4 today" },
                    { label: "Avg Opportunity Score", value: keywords.length > 0 ? (keywords.reduce((a, b: any) => a + (b.score || 0), 0) / keywords.length).toFixed(1) : "0.0", trend: "Market velocity" },
                  ].map((stat, i) => (
                    <div key={i} className="p-6 rounded-2xl bg-zinc-900/50 border border-zinc-800 hover:border-zinc-700 transition-all group">
                      <p className="text-sm text-zinc-500 mb-1">{stat.label}</p>
                      <div className="flex items-end gap-3">
                        <span className="text-3xl font-bold text-white leading-none">{stat.value}</span>
                        <span className="text-xs text-emerald-500 mb-1">{stat.trend}</span>
                      </div>
                    </div>
                  ))}
                </section>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
                  <section>
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-medium text-white">Top Rising</h3>
                      <button onClick={() => setCurrentTab("Pipelines")} className="text-xs text-purple-400 hover:underline">View All</button>
                    </div>
                    <div className="rounded-2xl border border-zinc-800 bg-zinc-900/30 overflow-hidden">
                      <table className="w-full text-left text-sm">
                        <tbody className="divide-y divide-zinc-800">
                          {keywords.slice(0, 5).map((kw) => (
                            <tr key={kw.id} className="hover:bg-zinc-800/10 transition-colors">
                              <td className="px-5 py-4">
                                <div className="font-medium text-white">{kw.text}</div>
                                <div className="text-xs text-zinc-500">{kw.source}</div>
                              </td>
                              <td className="px-5 py-4 text-right">
                                <span className={`text-[10px] uppercase tracking-wider font-bold ${kw.status === 'completed' ? 'text-emerald-500' : 'text-amber-500'}`}>
                                  {kw.status}
                                </span>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </section>

                  <section>
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-medium text-white">Latest Drafts</h3>
                      <button onClick={() => setCurrentTab("Articles")} className="text-xs text-purple-400 hover:underline">View All</button>
                    </div>
                    <div className="space-y-4">
                      {articles.slice(0, 3).map((art) => (
                        <div key={art.id} className="p-5 rounded-2xl border border-zinc-800 bg-zinc-900/40 hover:bg-zinc-900/60 transition-all flex justify-between items-center group">
                          <div>
                            <h4 className="text-white font-medium mb-1 group-hover:text-purple-400 transition-colors">{art.title}</h4>
                            <p className="text-xs text-zinc-500">/{art.slug}</p>
                          </div>
                          <button
                            onClick={() => setSelectedArticle(art)}
                            className="px-3 py-1 bg-emerald-500/10 text-emerald-400 rounded-lg text-xs font-medium hover:bg-emerald-500/20 transition-colors"
                          >
                            Read
                          </button>
                        </div>
                      ))}
                    </div>
                  </section>
                </div>
              </>
            )}

            {currentTab === "Pipelines" && (
              <section>
                <div className="rounded-2xl border border-zinc-800 bg-zinc-900/30 overflow-hidden">
                  <table className="w-full text-left text-sm">
                    <thead className="bg-zinc-800/50">
                      <tr>
                        <th className="px-6 py-4 font-medium text-zinc-400">Trend / Keyword</th>
                        <th className="px-6 py-4 font-medium text-zinc-400">Platform</th>
                        <th className="px-6 py-4 font-medium text-zinc-400 text-right">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-800">
                      {keywords.map((kw) => (
                        <tr key={kw.id} className="hover:bg-zinc-800/20 transition-colors">
                          <td className="px-6 py-5 font-medium text-white">{kw.text}</td>
                          <td className="px-6 py-5 text-zinc-400">{kw.source}</td>
                          <td className="px-6 py-5 text-right">
                            <span className={`px-2 py-1 rounded text-[10px] uppercase font-bold ${kw.status === 'completed' ? 'bg-emerald-500/10 text-emerald-500' : 'bg-amber-500/10 text-amber-500'}`}>
                              {kw.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            )}

            {currentTab === "Articles" && (
              <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {articles.map((art) => (
                  <div key={art.id} className="p-6 rounded-3xl border border-zinc-800 bg-zinc-900/30 hover:border-zinc-700 transition-all flex flex-col justify-between">
                    <div>
                      <div className="flex justify-between items-start mb-4">
                        <span className="text-[10px] uppercase tracking-widest text-zinc-500 font-bold">{art.status}</span>
                        <span className="text-zinc-600 text-[10px]">{art.published_at || "Draft"}</span>
                      </div>
                      <h3 className="text-xl font-semibold text-white mb-3 leading-snug">{art.title}</h3>
                      <p className="text-sm text-zinc-500 mb-6">slug: /{art.slug}</p>
                    </div>
                    <div className="flex flex-col gap-2">
                      <button onClick={() => setSelectedArticle(art)} className="w-full py-2 bg-white text-black rounded-xl font-medium hover:bg-zinc-200 transition-all">Read Content</button>
                      {art.status !== 'published' && (
                        <button onClick={() => handlePublish(art.id)} className="w-full py-2 bg-purple-600 text-white rounded-xl font-medium hover:bg-purple-700 transition-all">Publish to File (.md)</button>
                      )}
                      {art.status === 'published' && (
                        <div className="text-center py-2 text-emerald-500 text-xs font-bold uppercase tracking-widest">Saved to publications/</div>
                      )}
                    </div>
                  </div>
                ))}
              </section>
            )}

            {currentTab === "Segments" && (
              <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                {segments.map((seg) => (
                  <div key={seg.id} className="p-6 rounded-3xl bg-zinc-900/50 border border-zinc-800 hover:border-zinc-700 transition-all">
                    <div className="mb-6">
                      <h3 className="text-xl font-bold text-white mb-2">{seg.name}</h3>
                      <p className="text-xs text-zinc-500 leading-relaxed">{seg.description}</p>
                    </div>

                    <div className="space-y-3">
                      <div className="text-[10px] uppercase font-bold text-zinc-600 tracking-widest mb-1">Published Content ({seg.published_articles.length})</div>
                      {seg.published_articles.length > 0 ? (
                        seg.published_articles.map((art) => (
                          <div key={art.id} className="p-3 rounded-xl bg-zinc-800/30 border border-zinc-800 flex justify-between items-center group cursor-pointer hover:bg-zinc-800/50 transition-all" onClick={() => setSelectedArticle(articles.find(a => a.id === art.id) || null)}>
                            <span className="text-sm text-zinc-300 truncate pr-2 group-hover:text-white">{art.title}</span>
                            <div className="w-5 h-5 rounded-full bg-emerald-500/10 flex items-center justify-center">
                              <div className="w-1.5 h-1.5 bg-emerald-500 rounded-full" />
                            </div>
                          </div>
                        ))
                      ) : (
                        <div className="py-8 text-center text-zinc-600 text-xs italic border border-dashed border-zinc-800 rounded-2xl">
                          No articles published yet.
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </section>
            )}

            {currentTab === "Settings" && (
              <div className="flex flex-col items-center justify-center py-20 bg-zinc-900/20 rounded-3xl border-2 border-dashed border-zinc-800">
                <p className="text-zinc-500 font-medium">Settings module coming soon in Phase 2.</p>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
