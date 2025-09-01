import shutil
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape
import markdown, frontmatter
from collections import defaultdict

CONTENT_DIR = Path("content")
TEMPLATES_DIR = Path("templates")
DIST_DIR = Path("dist")
STATIC_DIR = Path("static")

def load_posts():
    posts = []
    # Search for all .md files recursively
    for md_file in CONTENT_DIR.rglob("*.md"):
        fm_post = frontmatter.load(md_file)
        date = datetime.fromisoformat(str(fm_post["date"])).date()
        html = markdown.markdown(
            fm_post.content, extensions=["fenced_code", "codehilite", "tables"]
        )
        posts.append({
            "date": date,
            "slug": md_file.stem,
            "title": fm_post.get("title", md_file.stem.title()),
            "tags": fm_post.get("tags", []),
            "author": fm_post.get("author", "Anon"),
            "content_html": html,
            "output_name": f"{md_file.stem}.html",
            "year": date.year,  # Añadir año para agrupar
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts

def group_posts_by_year(posts):
    """Group posts by year"""
    grouped = defaultdict(list)
    for post in posts:
        grouped[post["year"]].append(post)
    # Sort years from most recent to oldest
    return dict(sorted(grouped.items(), reverse=True))

def build():
    # prepare output
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    # copy static files
    if STATIC_DIR.exists():
        shutil.copytree(STATIC_DIR, DIST_DIR / "static")

    # Jinja
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    post_tpl = env.get_template("post.html")
    index_tpl = env.get_template("base.html")

    posts = load_posts()
    posts_by_year = group_posts_by_year(posts)

    # render individual posts
    for p in posts:
        html = post_tpl.render(post=p)
        (DIST_DIR / p["output_name"]).write_text(html, encoding="utf-8")

    # render index with posts grouped by year
    index_html = index_tpl.render(posts=posts, posts_by_year=posts_by_year)
    (DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")

if __name__ == "__main__":
    build()