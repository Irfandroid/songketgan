"""Generate songket motifs from the pretrained StyleGAN2-ADA generator.

Example:
    python infer.py --seeds 42,777 --truncation_psi 0.7 --outdir out
"""
import argparse
import os

import torch
from PIL import Image

import dnnlib
import legacy

DEFAULT_NETWORK = "models/network-snapshot-001818.pkl"


def load_generator(network_pkl, device):
    with dnnlib.util.open_url(network_pkl) as f:
        generator = legacy.load_network_pkl(f)["G_ema"]
    return generator.eval().to(device)


def z_for_seed(seed, z_dim):
    """Return a deterministic z ~ N(0, 1), the distribution used during training."""
    generator = torch.Generator().manual_seed(int(seed))
    return torch.randn(1, z_dim, generator=generator)


def parse_seeds(value):
    seeds = [int(part.strip()) for part in value.split(",") if part.strip()]
    if not seeds:
        raise argparse.ArgumentTypeError("minimal satu seed")
    if len(seeds) > 32:
        raise argparse.ArgumentTypeError("maksimal 32 seed per pemanggilan")
    return seeds


def generate(seeds, truncation_psi, outdir, network_pkl=DEFAULT_NETWORK, device=None):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    generator = load_generator(network_pkl, device)
    os.makedirs(outdir, exist_ok=True)
    paths = []

    for seed in seeds:
        z = z_for_seed(seed, generator.z_dim).to(device)
        with torch.inference_mode():
            img = generator(z, None, truncation_psi=truncation_psi, noise_mode="const")
        img = (img.permute(0, 2, 3, 1) * 127.5 + 128).clamp(0, 255).to(torch.uint8)
        path = os.path.join(outdir, f"songket_seed_{seed}.png")
        Image.fromarray(img[0].cpu().numpy(), "RGB").save(path)
        paths.append(path)
        print(f"saved {path}")
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=parse_seeds, default=parse_seeds("42"))
    parser.add_argument("--truncation_psi", type=float, default=0.7)
    parser.add_argument("--outdir", default="out")
    parser.add_argument("--network", default=DEFAULT_NETWORK)
    args = parser.parse_args()
    generate(args.seeds, args.truncation_psi, args.outdir, args.network)


if __name__ == "__main__":
    main()
