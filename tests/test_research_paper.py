import os
import re
import unittest
from PIL import Image

LATEX_DIR = os.path.abspath("research_paper_latex")
MAIN_TEX = os.path.join(LATEX_DIR, "main.tex")
BIB_FILE = os.path.join(LATEX_DIR, "references.bib")

class TestResearchPaperAndLaTeX(unittest.TestCase):

    def setUp(self):
        self.assertTrue(os.path.exists(MAIN_TEX), f"Missing main.tex at {MAIN_TEX}")
        with open(MAIN_TEX, "r", encoding="utf-8") as f:
            self.tex_content = f.read()

    def test_01_all_figures_exist_and_open(self):
        r"""Verify all \includegraphics files exist in figures/ or latex dir and can be opened."""
        # Regex to find \includegraphics[...]{filename}
        pattern = r"\\includegraphics(?:\[.*?\])?\{([^}]+)\}"
        figures = re.findall(pattern, self.tex_content)
        self.assertGreater(len(figures), 0, "No figures found in main.tex")

        for fig in figures:
            # Check possible extensions: .png, .pdf, .jpg, or exact
            found_path = None
            for ext in ["", ".png", ".pdf", ".jpg"]:
                cand1 = os.path.join(LATEX_DIR, "figures", fig + ext)
                cand2 = os.path.join(LATEX_DIR, fig + ext)
                if os.path.exists(cand1):
                    found_path = cand1
                    break
                elif os.path.exists(cand2):
                    found_path = cand2
                    break

            self.assertIsNotNone(found_path, f"Figure '{fig}' cited in main.tex was NOT found on disk!")
            
            # If PNG or JPG, verify it can be opened and decoded
            if found_path.endswith((".png", ".jpg", ".jpeg")):
                try:
                    with Image.open(found_path) as img:
                        img.verify()
                except Exception as e:
                    self.fail(f"Figure file '{found_path}' failed to open/decode: {e}")

    def test_02_citations_and_bibliography(self):
        r"""Check all \cite{...} keys are defined in the bibliography."""
        cite_pattern = r"\\cite\{([^}]+)\}"
        all_cites = re.findall(cite_pattern, self.tex_content)
        all_keys = set()
        for c in all_cites:
            for k in c.split(","):
                all_keys.add(k.strip())

        # Check in \bibitem{key} in main.tex or in references.bib
        bibitem_pattern = r"\\bibitem\{([^}]+)\}"
        bib_keys = set(re.findall(bibitem_pattern, self.tex_content))

        if os.path.exists(BIB_FILE):
            with open(BIB_FILE, "r", encoding="utf-8") as f:
                bib_content = f.read()
            entry_pattern = r"@\w+\{([^,]+),"
            bib_keys.update(re.findall(entry_pattern, bib_content))

        missing_keys = all_keys - bib_keys
        self.assertEqual(len(missing_keys), 0, f"Missing bibliography entries for citation keys: {missing_keys}")

    def test_03_labels_and_cross_references(self):
        r"""Check all \ref{...} references match defined \label{...}."""
        label_pattern = r"\\label\{([^}]+)\}"
        labels = set(re.findall(label_pattern, self.tex_content))

        ref_pattern = r"\\ref\{([^}]+)\}"
        refs = set(re.findall(ref_pattern, self.tex_content))

        unresolved_refs = refs - labels
        self.assertEqual(len(unresolved_refs), 0, f"Unresolved cross-references in main.tex: {unresolved_refs}")

if __name__ == "__main__":
    unittest.main()
