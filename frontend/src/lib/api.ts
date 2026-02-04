const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function fetchKeywords() {
    const res = await fetch(`${API_URL}/keywords`);
    if (!res.ok) throw new Error("Failed to fetch keywords");
    return res.json();
}

export async function fetchArticles() {
    const res = await fetch(`${API_URL}/articles`);
    if (!res.ok) throw new Error("Failed to fetch articles");
    return res.json();
}

export async function runPipeline() {
    const res = await fetch(`${API_URL}/pipeline/run`, { method: "POST" });
    if (!res.ok) throw new Error("Failed to run pipeline");
    return res.json();
}

export async function generateArticle(keywordId: number) {
    const res = await fetch(`${API_URL}/keywords/${keywordId}/generate`, { method: "POST" });
    if (!res.ok) throw new Error("Failed to generate article");
    return res.json();
}

export async function fetchSegments() {
    const res = await fetch(`${API_URL}/segments`);
    if (!res.ok) throw new Error("Failed to fetch segments");
    return res.json();
}

export async function publishArticle(articleId: number) {
    const res = await fetch(`${API_URL}/articles/${articleId}/publish`, { method: "POST" });
    if (!res.ok) throw new Error("Failed to publish article");
    return res.json();
}
