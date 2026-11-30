@echo off
cd /d C:\Users\sys\Desktop\AI_CANCER_DETECTION
C:\Users\sys\AppData\Local\Programs\Python\Python312\python.exe -u -m classification.train --config config.yaml --resume >> results\classification\vit_train.log 2>&1
