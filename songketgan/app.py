import os

import torch
from flask import Flask, render_template, request, send_file
from PIL import Image
from werkzeug.utils import secure_filename

import dnnlib
import legacy
from config import Config
from infer import z_for_seed

app = Flask(__name__)
app.config.from_object(Config)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(24)
app.static_folder = "static"

MAX_SEEDS = 8


def load_model(network_pkl):
    print(f'Loading networks from "{network_pkl}"...')
    with dnnlib.util.open_url(network_pkl) as f:
        generator = legacy.load_network_pkl(f)["G_ema"]
    return generator


G = load_model(app.config["NETWORK_PKL"])


def generate_images(seeds, truncation_psi, outdir):
    print("Generating images...")
    os.makedirs(outdir, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    generated_images = []

    for seed in seeds:
        print(f"Generating image for seed {seed}...")
        z = z_for_seed(seed, G.z_dim).to(device)
        with torch.inference_mode():
            img = G(z, None, truncation_psi=truncation_psi, noise_mode="const")
        img = (img.permute(0, 2, 3, 1) * 127.5 + 128).clamp(0, 255).to(torch.uint8)
        img_filename = f"image_seed_{seed}.png"
        Image.fromarray(img[0].cpu().numpy(), "RGB").save(os.path.join(outdir, img_filename))
        generated_images.append(img_filename)

    return generated_images


def parse_form():
    raw_seeds = request.form.get("seeds", "")
    try:
        seeds = [int(seed.strip()) for seed in raw_seeds.split(",") if seed.strip()]
    except ValueError:
        raise ValueError("Seed harus berupa angka yang dipisahkan koma.")
    if not 1 <= len(seeds) <= MAX_SEEDS:
        raise ValueError(f"Masukkan 1 sampai {MAX_SEEDS} seed.")
    try:
        truncation_psi = float(request.form.get("truncation_psi", 0.7))
    except ValueError:
        raise ValueError("Truncation psi harus berupa angka.")
    if not 0 <= truncation_psi <= 1.5:
        raise ValueError("Truncation psi harus di antara 0 dan 1.5.")
    return seeds, truncation_psi


@app.route("/")
def index():
    return render_template("index.html", truncation_psi=0.7)


@app.route("/generate", methods=["POST"])
def generate():
    try:
        seeds, truncation_psi = parse_form()
    except ValueError as exc:
        return render_template("index.html", error=str(exc), truncation_psi=0.7), 400

    images = generate_images(seeds, truncation_psi, app.config["OUTPUT_DIR"])
    return render_template("generate.html", images=images)


@app.route("/download_image/<filename>/<format>")
def download_image(filename, format):
    filename = secure_filename(filename)
    filepath = os.path.join(app.static_folder, "generated_images", filename)
    if not os.path.isfile(filepath):
        return "File not found", 404

    if format not in {"pdf", "jpg", "png"}:
        return "Invalid format specified", 400

    try:
        img = Image.open(filepath)
        if img.mode != "RGB":
            img = img.convert("RGB")
    except OSError:
        return "File not found", 404

    outdir = os.path.join(app.static_folder, "generated_images", format)
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.splitext(filename)[0]
    outpath = os.path.join(outdir, f"{stem}.{format}")
    img.save(outpath, {"jpg": "JPEG", "pdf": "PDF", "png": "PNG"}[format])
    return send_file(outpath, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
