"""CSS styles for the app."""

BASE_CSS = """
<style>
    .main {
        background-color: #0f172a;
        color: #e2e8f0;
        font-family: 'Poppins', 'Segoe UI', sans-serif;
    }
    h1, h2, h3 {
        color: #f43f5e;
        letter-spacing: 0.5px;
    }
    .story-container {
        background-color: #1f2937;
        border-radius: 14px;
        padding: 22px;
        margin: 14px 0;
        border: 1px solid #f43f5e;
        color: #e2e8f0;
        font-size: 18px;
        line-height: 1.7;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.35);
    }
    .image-container {
        background-color: #111827;
        border-radius: 14px;
        padding: 12px;
        margin: 14px 0;
        border: 1px solid #f43f5e;
        text-align: center;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.35);
    }
    .stButton > button {
        background: linear-gradient(120deg, #f43f5e, #f97316);
        color: white;
        border-radius: 14px;
        border: none;
        font-weight: 700;
        padding: 0.6rem 1rem;
        box-shadow: 0 8px 18px rgba(244, 63, 94, 0.35);
    }
    .stDownloadButton > button {
        border-radius: 14px;
        font-weight: 700;
    }
</style>
"""
