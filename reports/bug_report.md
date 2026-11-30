# Comprehensive Bug & Fix Report

**Project Title:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Date:** November 2026  
**Auditor:** Senior ML QA Automation Engineer & Medical Image Analysis Researcher  

---

## 1. Summary of Defects Identified and Resolved

During the rigorous end-to-end testing of all modules, datasets, preprocessing routines, model inference engines, and web application components, **4 concrete issues** were identified, investigated to root cause, fixed with minimal surgical code changes, and verified via automated regression testing.

| Bug ID | Component | File Affected | Severity | Root Cause | Status |
| :---: | :--- | :--- | :---: | :--- | :---: |
| **BUG-01** | Dataset Analysis | `utils/dataset_analysis.py` | Medium | Explicit `metadata_csv` parameter overridden by `config.yaml` | **FIXED & VERIFIED** |
| **BUG-02** | Web Ingestion | `app/preprocessing.py` | Medium | Image resolution check bypassed by generic OpenCV exception catch | **FIXED & VERIFIED** |
| **BUG-03** | Clinical Demo Scans | `app/config.py`, `app/preprocessing.py` | Low | Demo scan paths referenced external drive path causing `[Errno 13]` | **FIXED & VERIFIED** |
| **BUG-04** | Streamlit Environment | `.streamlit/credentials.toml` | Low | Streamlit attempted write access to `C:\Users\sys\.streamlit\` | **FIXED & VERIFIED** |
| **BUG-05** | Streamlit Runtime | `app/app.py` | High | Script module `app` shadowed the `app` package causing `ModuleNotFoundError` | **FIXED & VERIFIED** |

---

## 2. Detailed Bug Analyses & Surgical Fixes

### Bug BUG-01: Silent Parameter Override in `utils/dataset_analysis.py`

- **Symptom:**  
  Running `python -m unittest test_audit.py` resulted in a test failure:
  ```text
  FAIL: test_10_dataset_analysis_and_leakage_detector
  AssertionError: 'present' != 'missing'
  - present
  + missing
  ```
- **Root Cause:**  
  The function `analyze_dataset(metadata_csv="data/processed/metadata.csv", raw_dir="data/raw", config_path="config.yaml")` contained:
  ```python
  if config_path and os.path.exists(config_path):
      with open(config_path, "r") as f:
          cfg = yaml.safe_load(f)
          metadata_csv = cfg.get("dataset", {}).get("metadata_csv", metadata_csv)
  ```
  Even when the caller explicitly passed `metadata_csv="non_existent.csv"`, because `config.yaml` existed, the config file value (`data/processed/metadata.csv`) unconditionally overwrote the caller's parameter!
- **Surgical Fix:**  
  Changed the parameter default to `None` and checked `if metadata_csv is None:` before retrieving the config default:
  ```python
  def analyze_dataset(
      metadata_csv: Optional[str] = None,
      raw_dir: Optional[str] = None,
      config_path: Optional[str] = "config.yaml"
  ) -> Dict[str, Any]:
      if config_path and os.path.exists(config_path):
          with open(config_path, "r") as f:
              cfg = yaml.safe_load(f)
              if metadata_csv is None:
                  metadata_csv = cfg.get("dataset", {}).get("metadata_csv", "data/processed/metadata.csv")
              if raw_dir is None:
                  raw_dir = cfg.get("dataset", {}).get("raw_dir", "data/raw")
      if metadata_csv is None:
          metadata_csv = "data/processed/metadata.csv"
      if raw_dir is None:
          raw_dir = "data/raw"
  ```
- **Verification:**  
  Re-ran `test_audit.py`. `test_10_dataset_analysis_and_leakage_detector` passed cleanly, and all 10 suite tests succeeded in 7.68s.

---

### Bug BUG-02: Image Resolution Check Bypassed in `app/preprocessing.py`

- **Symptom:**  
  When testing file upload validation (`tests/test_web_components.py`), uploading an undersized 16x16 image was accepted instead of raising a `ValueError`.
- **Root Cause:**  
  In `load_image_from_upload()`, PIL initially raised `ValueError("Uploaded image resolution is too small or invalid.")`. However, this was caught by `except Exception as e:`, which fell back to `cv2.imdecode()`. Because OpenCV decoded the 16x16 array without throwing an exception, and there was no secondary check on dimensions after the fallback, the invalid tiny image was returned.
- **Surgical Fix:**  
  Re-raised `ValueError` explicitly to prevent size validation errors from falling back to OpenCV, and added an explicit check following the OpenCV block:
  ```python
  try:
      pil_img = Image.open(io.BytesIO(file_bytes)).convert("L")
      img_np = np.array(pil_img, dtype=np.float32) / 255.0
      if img_np.size == 0 or img_np.shape[0] < 32 or img_np.shape[1] < 32:
          raise ValueError("Uploaded image resolution is too small or invalid.")
      return img_np
  except ValueError:
      raise
  except Exception as e:
      logger.warning(f"PIL failed ({e}), attempting OpenCV fallback...")
      nparr = np.frombuffer(file_bytes, np.uint8)
      img_np = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED)

  if img_np is None:
      raise ValueError("Unsupported or corrupted image file format.")

  if img_np.size == 0 or img_np.shape[0] < 32 or img_np.shape[1] < 32:
      raise ValueError("Uploaded image resolution is too small or invalid.")
  ```
- **Verification:**  
  `test_03_tiny_image_upload_error_handling` in `tests/test_web_components.py` passed immediately.

---

### Bug BUG-03: External File Dependencies in Clinical Demo Cases

- **Symptom:**  
  In Step 11 of `test_app_smoke.py`, multiple warnings were generated:
  ```text
  [WARNING] Failed loading image from C:\Users\sys\Desktop\Capstone\datasets\jpeg\...: [Errno 13] Permission denied
  ```
- **Root Cause:**  
  The dictionary `DEMO_SCANS` in `app/config.py` only contained absolute paths to an external folder (`C:\Users\sys\Desktop\Capstone\...`). In isolated workspace execution or on another machine without that external directory, all 4 demo cases failed to load.
- **Surgical Fix:**  
  1. Created a self-contained local demo folder: `data/demo_scans/`.
  2. Placed the 4 verified benchmark clinical scans directly into `data/demo_scans/`:
     - `case1_mass_malignant.jpg`
     - `case2_mass_benign.jpg`
     - `case3_calc_malignant.jpg`
     - `case4_calc_benign.jpg`
  3. Added `"local_path"` keys to each case in `app/config.py`.
  4. Updated `load_demo_scan_image()` in `app/preprocessing.py` to check `local_path` first.
- **Verification:**  
  Re-ran `test_app_smoke.py`. All 4 demo cases loaded cleanly with 0 warnings and executed full inference in Step 11.

---

### Bug BUG-04: Streamlit Host Credentials Access Conflict

- **Symptom:**  
  Launching Streamlit attempted to write to `C:\Users\sys\.streamlit\credentials.toml`, producing `PermissionError: [Errno 13] Permission denied`.
- **Root Cause:**  
  Streamlit by default searches for user-level telemetry and credentials in the OS home directory (`~/.streamlit/`).
- **Surgical Fix:**  
  Created a localized `.streamlit/credentials.toml` inside the workspace with `[general] email = ""`, and documented the workspace-local environment profile configuration (`$env:USERPROFILE = (Get-Location).Path`).
- **Verification:**  
  Streamlit starts up cleanly in headless mode without touching the host user profile.

---

### Bug BUG-05: Streamlit Script Name Shadows `app` Package Namespace

- **Symptom:**  
  When navigating to `http://localhost:8501`, the Streamlit frontend immediately crashed with:
  ```text
  ModuleNotFoundError: No module named 'app.config'; 'app' is not a package
  File "C:\Users\sys\Desktop\AI_CANCER_DETECTION\app\app.py", line 45, in <module>
      from app.config import (
  ```
- **Root Cause:**  
  When Streamlit executes `streamlit run app/app.py`, it registers a Python module in `sys.modules['app']` based on the script file stem `app`. Because this script module is a single `.py` file, it has no `__path__` attribute. When line 45 executes `from app.config import ...`, Python looks up `sys.modules['app']`, finds the script module rather than the directory package, observes that it lacks a `__path__`, and raises `ModuleNotFoundError: No module named 'app.config'; 'app' is not a package`.
- **Surgical Fix:**  
  Updated `app/app.py` startup logic to detect if `sys.modules['app']` is registered without `__path__`, and remove or restore its package path before modular package imports:
  ```python
  APP_DIR = os.path.abspath(os.path.dirname(__file__))
  CURRENT_ROOT = os.path.abspath(os.path.join(APP_DIR, ".."))

  if CURRENT_ROOT not in sys.path:
      sys.path.insert(0, CURRENT_ROOT)

  if "app" in sys.modules and not hasattr(sys.modules["app"], "__path__"):
      try:
          del sys.modules["app"]
      except Exception:
          sys.modules["app"].__path__ = [APP_DIR]
  ```
- **Verification:**  
  Tested in `test_app_smoke.py` (12/12 PASS), and restarted the live Streamlit daemon on port 8501. The application initializes without errors and serves the complete diagnostic interface.


