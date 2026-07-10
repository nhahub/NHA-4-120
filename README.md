# 🎨 SDXL LoRA Fine-tuning — Human Action/Pose Generation

A project to customize (fine-tune) the **Stable Diffusion XL (SDXL)** model using **LoRA** to generate images of people performing different actions/poses (sitting, running, sleeping, eating, dancing, etc.) from a text prompt, along with an interactive **Gradio** user interface.

> This project was fully developed by **Micheal Amgad**.

---

## 📌 Project Overview

The project fine-tunes lightweight LoRA weights on top of `stabilityai/stable-diffusion-xl-base-1.0` using the **Human Action Recognition (HAR)** dataset from Kaggle, enabling the model to generate more realistic images of people performing specific actions than the base model alone.

### Key steps performed (inside the notebook):
1. Download the HAR dataset from Kaggle using `kaggle.json`.
2. Prepare text captions for each action class, and select a balanced sample of the data.
3. Generate embeddings for the captions using a BERT model (`all-MiniLM-L6-v2`) and analyze similarity between classes.
4. Preprocess the images (resize to 768×768) and create the `metadata.jsonl` file required for training.
5. Generate images with the base model *before* training as a reference for comparison.
6. Train LoRA weights on top of SDXL using the official `train_text_to_image_lora_sdxl.py` script from the Diffusers library.
7. Generate images after training using the fine-tuned model + a negative prompt to reduce distortions.
8. Evaluate the quality of generated images using the **FID (Fréchet Inception Distance)** metric.
9. Build a **Gradio** interface to interactively test the model.

---

## 🗂️ Project Structure

```
├── text2image_organized.ipynb        # Full notebook (data prep + training + evaluation)
├── kaggle.json                        # Kaggle API key to download the dataset
├── inference.py                       # ImageGenerator class: loads SDXL + merges LoRA + generates images
├── app.py                             # Gradio interface to run the project locally
└── models/
    └── pytorch_lora_weights.safetensors   # LoRA weights produced by training
```

---

## ⚙️ Requirements

- Python 3.10+
- A CUDA-capable GPU (strongly recommended; runs on CPU but very slowly)
- The following libraries:

```bash
pip install torch diffusers transformers accelerate peft gradio
```

> Note: To run the training cells inside the notebook on Colab/Kaggle, you'll also need:
> `kaggle`, `sentence-transformers`, `bitsandbytes`, `xformers`, `pytorch-fid`

---

## 🚀 How to Run

### 1) Retrain the model (optional)
Open `text2image_organized.ipynb` on Google Colab or Kaggle, upload `kaggle.json` at the first cell, then run the cells in order from the beginning of the notebook through the training section (section 8). You'll end up with a `pytorch_lora_weights.safetensors` file.

### 2) Run the image generation interface locally
1. Place the LoRA weights file inside the `models/` folder:
   ```
   models/pytorch_lora_weights.safetensors
   ```
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python app.py
   ```
4. Open your browser at:
   ```
   http://localhost:7860
   ```

You can also set a custom path for the LoRA weights via an environment variable:
```bash
export LORA_WEIGHTS_PATH=/path/to/pytorch_lora_weights.safetensors
python app.py
```

### 3) Using the interface
- Enter a **Prompt** in English describing the desired image (e.g., `a person dancing`).
- You can adjust the **Negative Prompt**, **Inference Steps**, **Guidance Scale**, and **Seed** to control the quality and variation of the output.
- Click **Generate Image** to get the result.

---

## 🧠 Technical Details

- **Base model:** `stabilityai/stable-diffusion-xl-base-1.0`
- **Improved VAE:** `madebyollin/sdxl-vae-fp16-fix` (to avoid color and detail issues)
- **Fine-tuning method:** LoRA (Low-Rank Adaptation) via the `train_text_to_image_lora_sdxl.py` script from 🤗 Diffusers
- **Image resolution:** 768×768
- **Evaluation metric:** FID, comparing the distribution of real vs. generated images

---

## 📊 Evaluation (FID)

The `pytorch-fid` library was used to compare a sample of real images against a sample of images generated with the same captions; a lower FID score means the generated images are closer to the real data distribution (better quality).

---

## ✍️ Developer

This project was designed and developed by **Micheal Amgad**, covering all stages of the project — from data preparation and training to evaluation and building the final user interface.

---

## ⚠️ Important Notes

- Do not share your `kaggle.json` file publicly, as it contains your personal Kaggle API key.
- Training the model takes a long time (over an hour on a T4 GPU), so avoid running any other cell in parallel during training.
