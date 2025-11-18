# Llama 3.2 3B Fine-tuning Pipeline with Unsloth

This repository contains a complete fine-tuning pipeline for Llama 3.2 3B using Unsloth on Google Colab.

## 🚀 Features

- **Efficient Fine-tuning**: Uses Unsloth for 2x faster training with lower memory usage
- **Google Colab Ready**: Optimized for Colab Pro with GPU support
- **LoRA/QLoRA**: Memory-efficient parameter-efficient fine-tuning
- **Multiple Export Formats**: Save as HuggingFace, GGUF, or quantized models
- **Production Ready**: Includes inference testing and deployment options

## 📋 Prerequisites

- Google Colab Pro account (for GPU access)
- HuggingFace account and API token
- Training datasets in JSONL format

## 🎯 Quick Start

### Step 1: Clone This Repository in Colab

Open Google Colab and run:

```python
!git clone https://github.com/Humbletraveler26/tinder_for_jobs.git
%cd tinder_for_jobs/fine-tuning-pipeline
```

### Step 2: Prepare Your Datasets

You have two options:

**Option A: Upload to Google Drive (Recommended)**
1. Create folder in Drive: `fine_tuning_datasets`
2. Upload your 4 JSONL files:
   - `comparison_combined.jsonl`
   - `diagnostic_cot_combined.jsonl`
   - `factual_qa_combined.jsonl`
   - `project_scoping_combined.jsonl`

**Option B: Direct Upload to Colab**
- Use the file upload cell in the notebook
- Note: Files will be deleted when session ends

### Step 3: Open and Run the Notebook

1. Open `llama3_2_3b_finetuning.ipynb` in Google Colab
2. Make sure GPU is enabled:
   - Runtime → Change runtime type → GPU → T4 (or better)
3. Run cells sequentially from top to bottom

## 📁 Dataset Format

Your JSONL files should follow one of these formats:

### Format 1: Instruction-Input-Output
```json
{"instruction": "What is photosynthesis?", "input": "", "output": "Photosynthesis is..."}
{"instruction": "Explain quantum physics", "input": "For a beginner", "output": "Quantum physics..."}
```

### Format 2: Prompt-Completion
```json
{"prompt": "Question: What is AI?", "completion": "AI is artificial intelligence..."}
```

### Format 3: Chat Messages
```json
{"messages": [{"role": "user", "content": "Hello"}, {"role": "assistant", "content": "Hi!"}]}
```

The notebook will auto-detect your format and handle it accordingly.

## ⚙️ Training Configuration

Default settings (modify in notebook as needed):

```python
max_seq_length = 2048           # Context window
load_in_4bit = True             # 4-bit quantization for memory efficiency
lora_rank = 16                  # LoRA rank (higher = more parameters)
learning_rate = 2e-4            # Learning rate
num_train_epochs = 3            # Number of training epochs
per_device_batch_size = 2       # Batch size per GPU
gradient_accumulation_steps = 4 # Effective batch size = 8
```

### Memory Requirements

| GPU | Max Batch Size | Max Sequence Length |
|-----|----------------|---------------------|
| T4 (16GB) | 2 | 2048 |
| V100 (16GB) | 4 | 2048 |
| A100 (40GB) | 8 | 4096 |

## 📊 Monitoring Training

The notebook includes:
- Real-time loss tracking
- Training progress bars
- Memory usage monitoring
- Sample inference testing

## 💾 Saving Your Model

### Local Save
```python
model.save_pretrained("llama3_2_3b_finetuned")
tokenizer.save_pretrained("llama3_2_3b_finetuned")
```

### Save to Google Drive
```python
!cp -r llama3_2_3b_finetuned /content/drive/MyDrive/
```

### Push to HuggingFace Hub
```python
model.push_to_hub("your-username/model-name", token=HF_TOKEN)
tokenizer.push_to_hub("your-username/model-name", token=HF_TOKEN)
```

### Export Quantized Formats
```python
# GGUF for llama.cpp/Ollama
model.save_pretrained_gguf("model", tokenizer, quantization_method="q4_k_m")

# Merged 16-bit model
model.save_pretrained_merged("model_16bit", tokenizer, save_method="merged_16bit")
```

## 🧪 Testing Your Model

After training, test with:

```python
FastLanguageModel.for_inference(model)

prompt = "Your test prompt here"
inputs = tokenizer([prompt], return_tensors="pt").to("cuda")

outputs = model.generate(
    **inputs,
    max_new_tokens=256,
    temperature=0.7,
    top_p=0.9,
)

response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(response)
```

## 🔧 Troubleshooting

### CUDA Out of Memory
- Reduce `per_device_train_batch_size` to 1
- Reduce `max_seq_length` to 1024
- Increase `gradient_accumulation_steps`

### Training Too Slow
- Ensure GPU is enabled in Colab
- Enable `packing=True` for short sequences
- Reduce `max_seq_length` if not needed

### Model Quality Issues
- Increase `num_train_epochs`
- Adjust `learning_rate` (try 1e-4 or 3e-4)
- Increase dataset size
- Increase LoRA `r` parameter

### Authentication Errors
- Verify HuggingFace token is valid
- Check internet connection
- Ensure Llama 3.2 access is granted in HF

## 📚 Resources

- [Unsloth Documentation](https://github.com/unslothai/unsloth)
- [Llama 3.2 Model Card](https://huggingface.co/meta-llama/Llama-3.2-3B)
- [LoRA Paper](https://arxiv.org/abs/2106.09685)
- [QLoRA Paper](https://arxiv.org/abs/2305.14314)

## 🔐 Security Note

**Important**: This notebook contains your HuggingFace token. For production:
1. Use environment variables or Colab secrets
2. Never commit tokens to public repos
3. Rotate tokens regularly

```python
# Better practice:
from google.colab import userdata
HF_TOKEN = userdata.get('HF_TOKEN')
```

## 📝 Dataset Structure Reference

Your local datasets are at:
```
/Users/metehanbarishaskok/pdf_cleaner/fizix_fine_tuning/final_training_data/
├── comparison_combined.jsonl
├── diagnostic_cot_combined.jsonl
├── factual_qa_combined.jsonl
└── project_scoping_combined.jsonl
```

Upload these to Google Drive or Colab before running the notebook.

## 🎓 Training Tips

1. **Start Small**: Test with 100 examples first
2. **Monitor Loss**: Should decrease steadily
3. **Save Checkpoints**: Every 100 steps recommended
4. **Test Early**: Run inference tests during training
5. **Version Control**: Track hyperparameters and results

## 📞 Support

For issues or questions:
- Check the troubleshooting section above
- Review Unsloth GitHub issues
- Check HuggingFace model discussions

## 📄 License

This pipeline is provided as-is. Please respect the licenses of:
- Llama 3.2 (Meta's license)
- Unsloth (Apache 2.0)
- Your training data

## 🙏 Acknowledgments

- [Unsloth AI](https://github.com/unslothai/unsloth) for the efficient training framework
- Meta for Llama 3.2
- HuggingFace for model hosting and transformers library

---

**Happy Fine-tuning! 🚀**
