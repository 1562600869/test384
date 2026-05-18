"""HTML模板系统 - 包含CSS样式和基础HTML模板"""


BASE_CSS = """
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #fafafa;
}

.container {
    display: flex;
    min-height: 100vh;
}

/* 侧边栏 */
.sidebar {
    width: 280px;
    background: #2c3e50;
    color: #ecf0f1;
    padding: 20px 0;
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    overflow-y: auto;
    z-index: 100;
}

.sidebar-header {
    padding: 0 20px 20px;
    border-bottom: 1px solid #34495e;
    margin-bottom: 20px;
}

.sidebar-header h1 {
    font-size: 1.5em;
    color: #3498db;
    margin-bottom: 10px;
}

.sidebar-header p {
    font-size: 0.9em;
    color: #95a5a6;
}

.search-box {
    padding: 0 20px;
    margin-bottom: 20px;
}

.search-box input {
    width: 100%;
    padding: 10px 15px;
    border: none;
    border-radius: 4px;
    background: #34495e;
    color: #ecf0f1;
    font-size: 0.9em;
    outline: none;
}

.search-box input::placeholder {
    color: #7f8c8d;
}

.search-results {
    padding: 0 20px;
    margin-bottom: 20px;
}

.search-result-item {
    padding: 8px 12px;
    background: #34495e;
    border-radius: 4px;
    margin-bottom: 5px;
    cursor: pointer;
    font-size: 0.85em;
}

.search-result-item:hover {
    background: #3d566e;
}

.search-result-type {
    color: #3498db;
    font-size: 0.75em;
    text-transform: uppercase;
    margin-right: 5px;
}

.nav-menu {
    padding: 0 20px;
}

.nav-group {
    margin-bottom: 15px;
}

.nav-group-title {
    font-size: 0.75em;
    text-transform: uppercase;
    color: #7f8c8d;
    letter-spacing: 1px;
    margin-bottom: 8px;
    padding: 0 10px;
}

.nav-item {
    display: block;
    padding: 6px 10px;
    color: #bdc3c7;
    text-decoration: none;
    border-radius: 4px;
    font-size: 0.9em;
    transition: all 0.2s;
}

.nav-item:hover {
    background: #34495e;
    color: #ecf0f1;
}

.nav-item.active {
    background: #3498db;
    color: white;
}

.nav-subgroup {
    margin-left: 15px;
    margin-top: 5px;
}

/* 主内容区 */
.content {
    flex: 1;
    margin-left: 280px;
    padding: 40px 60px;
    max-width: 1200px;
}

.breadcrumb {
    font-size: 0.9em;
    color: #7f8c8d;
    margin-bottom: 20px;
}

.breadcrumb a {
    color: #3498db;
    text-decoration: none;
}

.breadcrumb a:hover {
    text-decoration: underline;
}

.module-header {
    margin-bottom: 30px;
    padding-bottom: 20px;
    border-bottom: 2px solid #ecf0f1;
}

.module-header h1 {
    font-size: 2em;
    color: #2c3e50;
    margin-bottom: 10px;
}

.module-header .source-link {
    font-size: 0.85em;
    color: #7f8c8d;
}

.module-header .source-link a {
    color: #3498db;
    text-decoration: none;
}

/* 文档字符串 */
.docstring {
    background: white;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.docstring-summary {
    font-size: 1.1em;
    font-weight: 500;
    margin-bottom: 10px;
    color: #2c3e50;
}

.docstring-description {
    color: #555;
    margin-bottom: 15px;
    line-height: 1.7;
}

/* 章节标题 */
.section-title {
    font-size: 1.4em;
    color: #2c3e50;
    margin: 30px 0 15px;
    padding-bottom: 8px;
    border-bottom: 1px solid #ecf0f1;
}

.subsection-title {
    font-size: 1.15em;
    color: #34495e;
    margin: 20px 0 10px;
}

/* 类和函数卡片 */
.class-card, .function-card {
    background: white;
    border-radius: 8px;
    margin-bottom: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    overflow: hidden;
}

.card-header {
    background: #f8f9fa;
    padding: 15px 20px;
    border-bottom: 1px solid #ecf0f1;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.card-header:hover {
    background: #e9ecef;
}

.card-title {
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 1em;
    color: #2c3e50;
}

.card-kind {
    font-size: 0.75em;
    padding: 3px 8px;
    border-radius: 3px;
    background: #3498db;
    color: white;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.card-kind.class { background: #9b59b6; }
.card-kind.function { background: #3498db; }
.card-kind.method { background: #1abc9c; }
.card-kind.exception { background: #e74c3c; }

.card-body {
    padding: 20px;
}

/* 继承链 */
.inheritance-chain {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 15px;
    font-size: 0.9em;
}

.inheritance-link {
    color: #3498db;
    text-decoration: none;
    font-family: 'Consolas', 'Monaco', monospace;
}

.inheritance-link:hover {
    text-decoration: underline;
}

.inheritance-arrow {
    color: #95a5a6;
}

/* 参数列表 */
.params-list {
    list-style: none;
    margin: 15px 0;
}

.param-item {
    display: flex;
    margin-bottom: 10px;
    padding: 10px;
    background: #f8f9fa;
    border-radius: 4px;
}

.param-name {
    font-weight: 600;
    color: #2c3e50;
    min-width: 150px;
    font-family: 'Consolas', 'Monaco', monospace;
}

.param-type {
    color: #3498db;
    font-family: 'Consolas', 'Monaco', monospace;
    margin-right: 10px;
}

.param-desc {
    color: #555;
    flex: 1;
}

.param-optional {
    color: #f39c12;
    font-size: 0.8em;
    margin-left: 5px;
}

/* 类变量 */
.class-vars {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 10px;
    margin: 15px 0;
}

.class-var {
    background: #f8f9fa;
    padding: 12px;
    border-radius: 4px;
}

.class-var-name {
    font-weight: 600;
    font-family: 'Consolas', 'Monaco', monospace;
    color: #2c3e50;
}

.class-var-type {
    color: #3498db;
    font-size: 0.9em;
    font-family: 'Consolas', 'Monaco', monospace;
}

.class-var-value {
    color: #e67e22;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 0.9em;
}

/* 常量 */
.constants-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 15px;
}

.constant-item {
    background: white;
    padding: 15px;
    border-radius: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.constant-name {
    font-weight: 600;
    font-family: 'Consolas', 'Monaco', monospace;
    color: #8e44ad;
    margin-bottom: 5px;
}

.constant-type {
    color: #3498db;
    font-size: 0.9em;
    font-family: 'Consolas', 'Monaco', monospace;
}

.constant-value {
    color: #e67e22;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 0.9em;
    margin-top: 5px;
}

/* 代码块 */
.code-block {
    background: #282c34;
    border-radius: 6px;
    margin: 15px 0;
    overflow: auto;
}

.code {
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
    font-size: 0.85em;
    line-height: 1.5;
    color: #abb2bf;
    padding: 15px;
    margin: 0;
    overflow-x: auto;
}

.line-number {
    color: #5c6370;
    user-select: none;
    padding-right: 15px;
    border-right: 1px solid #3e4451;
    margin-right: 15px;
}

.kw { color: #c678dd; }
.str { color: #98c379; }
.num { color: #d19a66; }
.com { color: #5c6370; font-style: italic; }
.func { color: #61afef; }
.cls { color: #e5c07b; }
.built { color: #56b6c2; }
.exc { color: #e06c75; }
.op { color: #abb2bf; }
.dec { color: #c678dd; }
.id { color: #abb2bf; }

/* 返回类型 */
.returns-section {
    background: #f8f9fa;
    padding: 15px;
    border-radius: 4px;
    margin-top: 15px;
}

.returns-type {
    font-family: 'Consolas', 'Monaco', monospace;
    color: #3498db;
    font-weight: 600;
    margin-bottom: 5px;
}

.returns-desc {
    color: #555;
}

/* 异常 */
.raises-list {
    list-style: none;
    margin-top: 15px;
}

.raise-item {
    display: flex;
    margin-bottom: 8px;
    padding: 8px;
    background: #fef5f5;
    border-radius: 4px;
}

.raise-type {
    font-family: 'Consolas', 'Monaco', monospace;
    color: #e74c3c;
    font-weight: 600;
    min-width: 150px;
}

.raise-desc {
    color: #555;
}

/* 示例 */
.examples-section {
    background: #f0f8ff;
    padding: 15px;
    border-radius: 4px;
    margin-top: 15px;
}

/* 源文件视图 */
.source-view {
    background: white;
    border-radius: 8px;
    padding: 20px;
    margin-top: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

/* 装饰器 */
.decorators {
    margin-bottom: 5px;
}

.decorator {
    color: #9b59b6;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 0.9em;
}

/* 方法签名 */
.signature {
    font-family: 'Consolas', 'Monaco', monospace;
    background: #f8f9fa;
    padding: 15px;
    border-radius: 4px;
    margin: 10px 0;
    overflow-x: auto;
}

/* 交叉引用链接 */
.xref-link {
    color: #3498db;
    text-decoration: none;
    font-family: 'Consolas', 'Monaco', monospace;
}

.xref-link:hover {
    text-decoration: underline;
}

/* 索引页 */
.index-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.index-card {
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.index-card h3 {
    color: #2c3e50;
    margin-bottom: 10px;
    font-size: 1.1em;
}

.index-card a {
    color: #3498db;
    text-decoration: none;
    font-family: 'Consolas', 'Monaco', monospace;
}

.index-card a:hover {
    text-decoration: underline;
}

.index-list {
    list-style: none;
}

.index-list li {
    padding: 5px 0;
}

/* 子模块列表 */
.submodules-list {
    list-style: none;
    margin: 15px 0;
}

.submodules-list li {
    padding: 8px 0;
    border-bottom: 1px solid #ecf0f1;
}

.submodules-list a {
    color: #3498db;
    text-decoration: none;
    font-family: 'Consolas', 'Monaco', monospace;
}

.submodules-list a:hover {
    text-decoration: underline;
}

/* 移动端适配 */
@media (max-width: 768px) {
    .sidebar {
        width: 100%;
        position: relative;
        height: auto;
    }

    .content {
        margin-left: 0;
        padding: 20px;
    }

    .container {
        flex-direction: column;
    }
}
"""

BASE_JS = """
// 搜索功能
let searchIndex = null;
let searchTimeout = null;

async function loadSearchIndex() {
    try {
        const response = await fetch('search.json');
        searchIndex = await response.json();
    } catch (e) {
        console.error('加载搜索索引失败:', e);
    }
}

function fuzzySearch(query) {
    if (!searchIndex || !query) return [];

    const results = [];
    const lowerQuery = query.toLowerCase();

    for (const item of searchIndex) {
        const nameLower = item.name.toLowerCase();
        const qualnameLower = item.qualname.toLowerCase();
        const docLower = (item.docstring || '').toLowerCase();

        let score = 0;

        if (nameLower === lowerQuery) {
            score = 100;
        } else if (nameLower.startsWith(lowerQuery)) {
            score = 80;
        } else if (nameLower.includes(lowerQuery)) {
            score = 50;
        } else if (qualnameLower.includes(lowerQuery)) {
            score = 30;
        } else if (docLower.includes(lowerQuery)) {
            score = 10;
        }

        if (score > 0) {
            results.push({ ...item, score });
        }
    }

    return results.sort((a, b) => b.score - a.score).slice(0, 10);
}

function displayResults(results) {
    const container = document.getElementById('search-results');
    if (!container) return;

    if (results.length === 0) {
        container.innerHTML = '<div style="color: #7f8c8d; font-size: 0.85em;">无匹配结果</div>';
        return;
    }

    container.innerHTML = results.map(item => {
        return `
            <div class="search-result-item" onclick="window.location.href='${item.url}'">
                <span class="search-result-type">${item.type}</span>
                ${item.qualname}
            </div>
        `;
    }).join('');
}

function handleSearch(event) {
    const query = event.target.value;

    if (searchTimeout) {
        clearTimeout(searchTimeout);
    }

    searchTimeout = setTimeout(() => {
        const results = fuzzySearch(query);
        displayResults(results);
    }, 200);
}

document.addEventListener('DOMContentLoaded', () => {
    loadSearchIndex();

    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', handleSearch);
    }
});
"""


def get_base_template(title: str, project_name: str, sidebar_html: str, content_html: str, breadcrumb: str = "") -> str:
    """生成基础HTML页面模板"""
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - {project_name} 文档</title>
    <style>{BASE_CSS}</style>
</head>
<body>
    <div class="container">
        <aside class="sidebar">
            {sidebar_html}
        </aside>
        <main class="content">
            {breadcrumb}
            {content_html}
        </main>
    </div>
    <script>{BASE_JS}</script>
</body>
</html>
"""


def get_sidebar_html(project_name: str, modules: list, current_module: str = None) -> str:
    """生成侧边栏HTML"""
    module_links = []
    for mod in sorted(modules, key=lambda m: m.qualname):
        active = 'active' if mod.qualname == current_module else ''
        module_links.append(
            f'<a href="{mod.name}.html" class="nav-item {active}">{mod.qualname}</a>'
        )

    return f"""
        <div class="sidebar-header">
            <h1>{project_name}</h1>
            <p>API 文档</p>
        </div>
        <div class="search-box">
            <input type="text" id="search-input" placeholder="搜索模块、类、函数...">
        </div>
        <div id="search-results" class="search-results"></div>
        <nav class="nav-menu">
            <div class="nav-group">
                <div class="nav-group-title">首页</div>
                <a href="index.html" class="nav-item {'active' if current_module is None else ''}">项目概览</a>
            </div>
            <div class="nav-group">
                <div class="nav-group-title">模块</div>
                {''.join(module_links)}
            </div>
        </nav>
    """


def get_breadcrumb(items: list) -> str:
    """生成面包屑导航"""
    parts = ['<a href="index.html">首页</a>']
    for i, item in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span>{item}</span>')
        else:
            parts.append(f'<a href="{item.lower()}.html">{item}</a>')
    return f'<div class="breadcrumb">{" » ".join(parts)}</div>'
