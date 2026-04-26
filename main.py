import sys
import os
import re
import glob
import shutil
import webbrowser
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTextEdit, QVBoxLayout, 
                             QWidget, QDialog, QPushButton, QMessageBox, QFileDialog)
from PyQt6.QtGui import QAction
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import pyqtSignal

# ==========================================
# 1. 시스템 설정
# ==========================================
IR_DIR = "./ir_files"
DOCS_DIR = "./docs"
IMG_DIR = "./docs/images"

for d in [IR_DIR, DOCS_DIR, IMG_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# 2. HTML 통합 템플릿
# ==========================================
BASE_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Seoyul Jeon | Research Archive</title>
    <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
    <script>
        MathJax = { tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']] } };
    </script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    
    <style>
        body { font-family: 'Roboto', -apple-system, sans-serif; margin: 0; padding: 0; color: #222; background-color: #fff; line-height: 1.6; display: flex; flex-direction: column; min-height: 100vh; }
        .container { max-width: 900px; margin: 0 auto; padding: 0 20px; flex: 1; width: 100%; box-sizing: border-box; }
        .accent-color { color: #b31b1b; } 

        /* 상단 네비게이션 */
        header { border-bottom: 1px solid #eee; padding: 15px 0; background: #fff; }
        nav { max-width: 900px; margin: 0 auto; padding: 0 20px; display: flex; justify-content: flex-end; align-items: center; gap: 20px; font-size: 1.1em; font-weight: 300; }
        nav a { text-decoration: none; color: #555; transition: color 0.2s; }
        nav a:hover, nav a.active { color: #b31b1b; }

        /* 대문(Index) 전용 스타일 */
        .hero { margin-top: 50px; margin-bottom: 30px; }
        .hero h1 { font-size: 3.5em; font-weight: 300; margin: 0 0 10px 0; letter-spacing: -1px; }
        .hero p { font-size: 1.2em; color: #444; margin: 0; font-weight: 300; }
        .notice-banner { background-color: #fff3cd; border: 1px solid #ffeeba; color: #856404; padding: 15px 20px; border-radius: 4px; margin-bottom: 30px; font-weight: 400; }
        .bio-section { display: flex; gap: 40px; margin-bottom: 50px; align-items: flex-start; }
        .bio-text { flex: 2; font-size: 1.1em; font-weight: 300; }
        .bio-image { flex: 1; text-align: center; }
        .bio-image img { max-width: 100%; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }

        /* 카드 그리드 스타일 (목록용) */
        .post-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; margin-top: 20px; margin-bottom: 40px; }
        .post-card { background: #fdfdfd; padding: 20px; border-radius: 6px; border: 1px solid #eaeaea; text-decoration: none; color: inherit; transition: transform 0.2s, box-shadow 0.2s; display: flex; flex-direction: column; }
        .post-card:hover { transform: translateY(-3px); box-shadow: 0 5px 15px rgba(0,0,0,0.05); border-color: #ddd; }
        .post-title { font-size: 1.1em; font-weight: 500; margin: 0 0 8px 0; color: #222; }
        .post-meta { font-size: 0.85em; color: #777; margin-bottom: 12px; }
        .badge { align-self: flex-start; padding: 3px 8px; border-radius: 3px; font-size: 0.75em; font-weight: 500; }
        .badge-paper { background: #fce4ec; color: #b31b1b; }
        .badge-wiki { background: #e3f2fd; color: #1565c0; }

        /* 논문 리뷰 페이지 특화 스타일 */
        h1.page-title { border-bottom: 2px solid #eaeaea; padding-bottom: 10px; margin-bottom: 30px; font-weight: 500; font-size: 2.2em; }
        .review-block { display: grid; grid-template-columns: 3fr 1fr; gap: 30px; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 1px dashed #eaeaea; }
        .content { font-size: 1.05em; }
        .parsed-img { max-width: 100%; border: 1px solid #ddd; border-radius: 4px; margin: 15px auto; display: block; }
        .vocab-list { background-color: #f4f6f8; padding: 15px; border-radius: 8px; border-left: 4px solid #b31b1b; font-size: 0.9em; align-self: start; }
        .vocab-list.empty { background: transparent; border: none; padding: 0; }
        .vocab-word { font-weight: bold; color: #2c3e50; display: block; margin-top: 5px; }
        .vocab-meaning { color: #555; display: block; margin-bottom: 10px; }
        .inline-vocab { font-weight: 600; cursor: pointer; background-color: #fff0f0; padding: 0 4px; border-radius: 3px; }
        .inline-vocab sup { color: #b31b1b; font-weight: bold; }
        .highlight-active { background-color: #ffeaa7 !important; transition: 0.2s; }

        footer { background-color: #222; color: #aaa; text-align: center; padding: 20px 0; font-size: 0.9em; margin-top: auto; }

        @media (max-width: 768px) {
            .review-block { grid-template-columns: 1fr; gap: 15px; }
            .vocab-list { border-left: none; border-top: 4px solid #b31b1b; }
            .bio-section { flex-direction: column; }
            nav { flex-wrap: wrap; justify-content: center; }
            .hero h1 { font-size: 2.5em; }
        }
    </style>
    <script>
        function h(id) { document.getElementById('in-'+id).classList.add('highlight-active'); document.getElementById('sd-'+id).classList.add('highlight-active'); }
        function u(id) { document.getElementById('in-'+id).classList.remove('highlight-active'); document.getElementById('sd-'+id).classList.remove('highlight-active'); }
    </script>
</head>
<body>
    <header>
        <nav>
            <a href="index.html">about</a>
            <a href="papers.html">papers</a>
            <a href="concepts.html">concepts</a>
            <a href="cv.pdf" target="_blank">CV</a>
        </nav>
    </header>
    
    <div class="container">
        {CONTENT}
    </div>

    <footer>
        © Copyright 2026 Seoyul Jeon. Built with Custom Python Compiler.
    </footer>
</body>
</html>"""

# ==========================================
# 3. 컴파일러 엔진
# ==========================================
class CompilerEngine:
    @staticmethod
    def parse_review(content, meta):
        blocks = content.split('\n\n')
        html_blocks = []
        global_vocab = 1

        for block in blocks:
            if not block.strip(): continue
            vocab_list = []
            
            block = re.sub(r'\[IMAGE:\s*(.*?)]', r'<img src="\1" class="parsed-img">', block)
            
            def vocab_replacer(match):
                nonlocal global_vocab
                ko, en = match.group(1), match.group(2)
                vid = f"v{global_vocab}"
                vocab_list.append({'id': vid, 'num': global_vocab, 'ko': ko, 'en': en})
                rep = f'<span class="inline-vocab" id="in-{vid}" onmouseover="h(\'{vid}\')" onmouseout="u(\'{vid}\')">{ko}<sup>{global_vocab}</sup></span>'
                global_vocab += 1
                return rep
                
            block = re.sub(r'\[(.*?):(.*?)]', vocab_replacer, block)
            
            # [수정된 부분] 로마 숫자(I, II, III...) 및 알파벳(A, B, C...) 모두 인식
            block = re.sub(r'^([IVX]+)\.\s+(.*)', r'<h2>\1. \2</h2>', block, flags=re.M)
            block = re.sub(r'^([A-Z])\.\s+(.*)', r'<h3>\1. \2</h3>', block, flags=re.M)

            math_blocks = []
            def math_replacer(match):
                math_blocks.append(match.group(0))
                return f"__MATH_BLOCK_{len(math_blocks)-1}__"
            
            block = re.sub(r'\$\$.*?\$\$', math_replacer, block, flags=re.DOTALL)
            
            content_html = block.replace('\n', '<br>')
            
            for i, math_text in enumerate(math_blocks):
                content_html = content_html.replace(f"__MATH_BLOCK_{i}__", math_text)
            
            if vocab_list:
                vocab_html = "".join([f'<div id="sd-{v["id"]}" onmouseover="h(\'{v["id"]}\')" onmouseout="u(\'{v["id"]}\')"><span class="vocab-word">{v["num"]}. {v["ko"]}</span><span class="vocab-meaning">{v["en"]}</span></div>' for v in vocab_list])
                html_blocks.append(f'<div class="review-block"><div class="content">{content_html}</div><div class="vocab-list">{vocab_html}</div></div>')
            else:
                html_blocks.append(f'<div class="review-block"><div class="content">{content_html}</div><div class="vocab-list empty"></div></div>')

        title = meta.get("Title", "Untitled")
        header = f"<h1 class='page-title'>{title}</h1>"
        return header + "".join(html_blocks)

    @staticmethod
    def build_entire_site():
        papers_cards = ""
        concepts_cards = ""
        
        for txt_file in glob.glob(os.path.join(IR_DIR, "*.txt")):
            with open(txt_file, 'r', encoding='utf-8') as f:
                raw_text = f.read()

            meta = {}
            if raw_text.startswith("---"):
                parts = raw_text.split("---", 2)
                if len(parts) >= 3:
                    for line in parts[1].strip().split('\n'):
                        if ":" in line:
                            k, v = line.split(":", 1)
                            meta[k.strip()] = v.strip()
                    raw_text = parts[2].strip()

            page_content = CompilerEngine.parse_review(raw_text, meta)
            target_filename = os.path.basename(txt_file).replace(".txt", ".html")
            
            final_html = BASE_HTML.replace("{CONTENT}", page_content)
            
            with open(os.path.join(DOCS_DIR, target_filename), "w", encoding="utf-8") as f:
                f.write(final_html)

            title = meta.get("Title", "Untitled")
            date = meta.get("Date", "")
            doc_type = meta.get("Type", "Paper")
            badge_class = "badge-paper" if doc_type == "Paper" else "badge-wiki"
            
            card = f'<a href="{target_filename}" class="post-card"><h3 class="post-title">{title}</h3><div class="post-meta">{date}</div><span class="badge {badge_class}">{doc_type}</span></a>'
            
            if doc_type == "Paper":
                papers_cards += card
            else:
                concepts_cards += card

        about_html = f"""
        <div class="hero">
            <h1>Seoyul Jeon</h1>
            <p><span class="accent-color">KAIST School of Computing</span> | Research Intern @ CyPhy Lab</p>
        </div>
        <div class="notice-banner">
            🚧 <strong>Notice:</strong> This website is currently under construction. Some pages and links may contain placeholder data from the template.
        </div>
        <div class="bio-section">
            <div class="bio-text">
                <p>Hi, I'm Seoyul Jeon, currently pursuing my B.S. in Computer Science (with a minor in Electrical Engineering) at KAIST. I am currently a Research Intern at the Sensing Intelligence and Cyber-Physical Security (CyPhy) Lab.</p>
                <p>My primary research interests lie in the intersection of Physical AI, focusing on sensing technologies like Wi-Fi CSI and integrating virtual intelligence with physical systems to solve complex real-world problems.</p>
            </div>
            <div class="bio-image">
                <img src="./images/profile_placeholder.jpg" alt="Seoyul Jeon Profile">
            </div>
        </div>
        """

        papers_page = f"<h1 class='page-title'>📚 Paper Reviews</h1><div class='post-grid'>{papers_cards}</div>"
        concepts_page = f"<h1 class='page-title'>🧠 Concepts & Wiki</h1><div class='post-grid'>{concepts_cards}</div>"

        for fname, content in [("index.html", about_html), ("papers.html", papers_page), ("concepts.html", concepts_page)]:
            with open(os.path.join(DOCS_DIR, fname), "w", encoding="utf-8") as f:
                f.write(BASE_HTML.replace("{CONTENT}", content))

# ==========================================
# 4. GUI 프론트엔드
# ==========================================
class MathEditor(QDialog):
    formula_signal = pyqtSignal(str)
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Math Editor")
        self.resize(700, 300)
        self.layout = QVBoxLayout(self)
        self.browser = QWebEngineView()
        self.browser.setHtml('<!DOCTYPE html><html><head><script defer src="https://unpkg.com/mathlive"></script></head><body style="display:flex; justify-content:center; align-items:center; height:80vh;"><math-field id="mf" style="font-size: 32px; padding: 15px; width: 90%;"></math-field><script>window.getLatex = () => document.getElementById("mf").value;</script></body></html>')
        self.layout.addWidget(self.browser)
        btn = QPushButton("본문에 수식 삽입")
        btn.clicked.connect(lambda: self.browser.page().runJavaScript("window.getLatex();", self.emit_latex))
        self.layout.addWidget(btn)
        
    def emit_latex(self, latex):
        if latex: self.formula_signal.emit(f"$$\n{latex}\n$$"); self.accept()

class ResearchIDE(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Research IDE (Compiler v5.1)")
        self.resize(900, 700)
        self.current_file = None
        
        self.editor = QTextEdit()
        self.editor.setAcceptRichText(False) 
        self.editor.setStyleSheet("font-family: Consolas; font-size: 15px; padding: 10px;")
        
        sample_text = "---\nTitle: 논문 리뷰\nType: Paper\nDate: 2026-04-26\n---\nI. Introduction\n이 논문은 [강건성:Robustness]을 설명합니다.\n"
        self.editor.setPlainText(sample_text)
        self.setCentralWidget(self.editor)

        menu = self.menuBar()
        file_m = menu.addMenu("File")
        
        open_act = QAction("Open", self)
        open_act.setShortcut("Ctrl+O")
        open_act.triggered.connect(self.open_file)
        file_m.addAction(open_act)
        
        save_act = QAction("Save", self)
        save_act.setShortcut("Ctrl+S")
        save_act.triggered.connect(self.save_file)
        file_m.addAction(save_act)

        ins_m = menu.addMenu("Insert")
        img_act = QAction("Image (Ctrl+I)", self)
        img_act.setShortcut("Ctrl+I")
        img_act.triggered.connect(self.insert_image)
        ins_m.addAction(img_act)
        
        math_act = QAction("Math (Alt+M)", self)
        math_act.setShortcut("Alt+M")
        math_act.triggered.connect(self.insert_math)
        ins_m.addAction(math_act)

        build_m = menu.addMenu("Build")
        comp_act = QAction("Compile Site (F5)", self)
        comp_act.setShortcut("F5")
        comp_act.triggered.connect(self.compile_site)
        build_m.addAction(comp_act)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "파일 불러오기", IR_DIR, "Text Files (*.txt);;All Files (*)")
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.editor.setPlainText(f.read())
            self.current_file = path
            self.statusBar().showMessage(f"Opened: {self.current_file}", 3000)

    def save_file(self):
        if not self.current_file:
            text = self.editor.toPlainText()
            title = "Untitled"
            if text.startswith("---"):
                for line in text.split("---", 2)[1].split('\n'):
                    if line.startswith("Title:"):
                        title = line.split(":", 1)[1].strip()
                        break
            
            safe_title = re.sub(r'[\\/*?:"<>|]', "", title).replace(" ", "_")
            default_path = os.path.join(IR_DIR, f"{safe_title}.txt")

            path, _ = QFileDialog.getSaveFileName(self, "Save", default_path, "Text Files (*.txt)")
            if not path: return False
            self.current_file = path

        with open(self.current_file, "w", encoding="utf-8") as f:
            f.write(self.editor.toPlainText())
        self.statusBar().showMessage(f"Saved: {self.current_file}", 3000)
        return True

    def insert_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "이미지 선택", "", "Images (*.png *.jpg *.jpeg *.gif)")
        if path:
            filename = os.path.basename(path)
            dest_path = os.path.join(IMG_DIR, filename)
            shutil.copy(path, dest_path)
            self.editor.insertPlainText(f"\n[IMAGE: ./images/{filename}]\n")

    def insert_math(self):
        dialog = MathEditor()
        dialog.formula_signal.connect(lambda ltx: self.editor.insertPlainText(f"\n{ltx}\n"))
        dialog.exec()

    def compile_site(self):
        if not self.save_file(): return
        CompilerEngine.build_entire_site()
        QMessageBox.information(self, "성공", "컴파일 완료! 브라우저를 엽니다.")
        
        target_html = os.path.basename(self.current_file).replace(".txt", ".html")
        webbrowser.open('file://' + os.path.realpath(os.path.join(DOCS_DIR, target_html)))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = ResearchIDE()
    window.show()
    sys.exit(app.exec())