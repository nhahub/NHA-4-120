import gradio as gr
from inference import ImageGenerator
import os

# تهيئة موديل توليد الصور
weights_path = os.getenv("LORA_WEIGHTS_PATH", "models/pytorch_lora_weights.safetensors")
generator = ImageGenerator(lora_weights_path=weights_path)

DEFAULT_NEGATIVE = (
    "deformed, distorted, disfigured, extra limbs, extra arms, extra legs, "
    "missing limbs, bad anatomy, blurry face, mutated hands, poorly drawn face, low quality"
)

def ui_predict(prompt, negative_prompt, num_steps, guidance_scale, seed):
    if not prompt.strip():
        return None, "❌ يرجى كتابة وصف (Prompt) أولاً."
    try:
        img = generator.generate(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_steps=num_steps,
            guidance_scale=guidance_scale,
            seed=seed
        )
        return img, "✅ تم توليد الصورة بنجاح!"
    except Exception as e:
        return None, f"❌ حدث خطأ: {str(e)}"

# بناء واجهة المستخدم الرسومية
with gr.Blocks(title="AI Image Generator", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎨 SDXL LoRA Image Generator")
    gr.Markdown("قم بكتابة وصف باللغة الإنجليزية لتوليد الصورة المطلوبة باستخدام النموذج بعد تحسينه.")
    
    with gr.Row():
        with gr.Column():
            prompt_input = gr.Textbox(label="📝 Prompt (الوصف)", placeholder="Describe the image you want to generate...", lines=2)
            negative_input = gr.Textbox(label="🚫 Negative Prompt (مستبعدات)", value=DEFAULT_NEGATIVE, lines=2)
            steps_slider = gr.Slider(10, 50, value=30, step=5, label="Inference Steps (خطوات التوليد)")
            guidance_slider = gr.Slider(1, 15, value=7.5, step=0.5, label="Guidance Scale (درجة الالتزام بالوصف)")
            seed_input = gr.Number(label="Seed", value=42)
            generate_btn = gr.Button("🚀 Generate Image (توليد)", variant="primary")
            status_output = gr.Textbox(label="Status (الحالة)", interactive=False)
        
        with gr.Column():
            image_output = gr.Image(label="Generated Image (الصورة المولّدة)")

    generate_btn.click(
        fn=ui_predict,
        inputs=[prompt_input, negative_input, steps_slider, guidance_slider, seed_input],
        outputs=[image_output, status_output]
    )

if __name__ == "__main__":
    # تشغيل خادم Gradio على بورت 7860 متاح للجميع داخل الحاوية
    demo.launch(server_name="0.0.0.0", server_port=7860)
