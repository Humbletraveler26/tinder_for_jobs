# Quick Start Guide

Get your Llama 3.2 3B fine-tuning running in under 5 minutes!

## 🚀 Steps

### 1️⃣ Open in Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Humbletraveler26/tinder_for_jobs/blob/main/fine-tuning-pipeline/llama3_2_3b_finetuning.ipynb)

Or manually:
```python
!git clone https://github.com/Humbletraveler26/tinder_for_jobs.git
%cd tinder_for_jobs/fine-tuning-pipeline
```

### 2️⃣ Enable GPU

- Click: **Runtime** → **Change runtime type**
- Select: **T4 GPU** (or better if available)
- Click: **Save**

### 3️⃣ Upload Your Data

Upload these 4 files to your Google Drive at `/MyDrive/fine_tuning_datasets/`:

```
comparison_combined.jsonl
diagnostic_cot_combined.jsonl
factual_qa_combined.jsonl
project_scoping_combined.jsonl
```

From your local path:
```
/Users/metehanbarishaskok/pdf_cleaner/fizix_fine_tuning/final_training_data/
```

### 4️⃣ Run the Notebook

Open `llama3_2_3b_finetuning.ipynb` and run all cells in order (Runtime → Run all)

That's it! ✨

## ⏱️ Training Time

| GPU | Batch Size | ~Time for 1000 examples |
|-----|------------|-------------------------|
| T4 | 2 | ~45 minutes |
| V100 | 4 | ~25 minutes |
| A100 | 8 | ~15 minutes |

## 💾 Your Model Will Be Saved To

- Local: `/content/llama3_2_3b_finetuned`
- Drive: `/content/drive/MyDrive/llama3_2_3b_finetuned`

## 🧪 Test Your Model

```python
# Already in the notebook!
FastLanguageModel.for_inference(model)
prompt = "Your question here"
# ... generates response
```

## ❓ Issues?

Check the [troubleshooting section](README.md#-troubleshooting) in the main README.

## 📚 Need More Details?

See the complete [README.md](README.md) for:
- Detailed configuration options
- Dataset format requirements
- Advanced features
- Export options
