import torch
from diffusers import StableDiffusionXLPipeline, AutoencoderKL
import gc
import os

class ImageGenerator:
    def __init__(self, lora_weights_path="models/pytorch_lora_weights.safetensors"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.lora_weights_path = lora_weights_path
        self.pipe = None
        self.load_model()

    def load_model(self):
        print("⏳ جاري تحميل نموذج Stable Diffusion XL...")
        
        # استخدام VAE محسّن لتفادي مشاكل الألوان والدقة
        vae = AutoencoderKL.from_pretrained(
            "madebyollin/sdxl-vae-fp16-fix",
            torch_dtype=torch.float16
        )
        
        # تحميل النموذج الأساسي
        self.pipe = StableDiffusionXLPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            vae=vae,
            torch_dtype=torch.float16,
            variant="fp16",
            low_cpu_mem_usage=True
        )
        
        # دمج أوزان الـ LoRA الخاصة بك إذا كانت موجودة
        if os.path.exists(self.lora_weights_path):
            print(f"✅ تم العثور على أوزان LoRA في: {self.lora_weights_path}. جاري دمجها...")
            self.pipe.load_lora_weights(self.lora_weights_path)
        else:
            print("⚠️ لم يتم العثور على ملف LoRA. سيتم التوليد باستخدام النموذج الأساسي فقط.")

        self.pipe.to(self.device)
        print("🚀 النموذج جاهز للاستخدام!")

    def generate(self, prompt, negative_prompt="", num_steps=30, guidance_scale=7.5, seed=42):
        if self.device == "cuda":
            generator = torch.Generator("cuda").manual_seed(int(seed)) if seed > 0 else None
        else:
            generator = torch.Generator().manual_seed(int(seed)) if seed > 0 else None

        try:
            with torch.inference_mode():
                image = self.pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    num_inference_steps=int(num_steps),
                    guidance_scale=float(guidance_scale),
                    height=768,
                    width=768,
                    generator=generator
                ).images[0]
            
            # تنظيف الذاكرة بشكل مستمر لمنع حدوث Out of Memory (OOM)
            if self.device == "cuda":
                gc.collect()
                torch.cuda.empty_cache()
                
            return image
        except Exception as e:
            print(f"❌ خطأ أثناء التوليد: {e}")
            raise e
