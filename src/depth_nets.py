"""S6: runs a depth network on photos of tablets. The next step, from its output to millimetres, is relief.py.

Usage: depth_nets.py --net marigold|v2-large|v2-small|da3|moge2 [name ...]

  marigold   Marigold V2, depth and normals. Our choice: Apache-2.0, but 46 GB of weights and about 80 s for six photos (one measurement, Apple M5 Max)
  v2-large   Depth Anything V2 Large. For quick drafts and small computers: 1.3 GB, about 0.5 s a photo. Its weights are CC BY-NC 4.0: no commercial use
  v2-small   Depth Anything V2 Small, Apache-2.0
  da3        Depth Anything 3, DA3MONO-LARGE, Apache-2.0
  moge2      MoGe-2, depth and normals. Its weights are CC BY-NC-SA 4.0: no commercial use

Photos: JOINS_DATA/depth/photos/<name>.png, one side of a tablet cut out on black, about 20 pixels per millimetre. Without names: all of them.
Output: JOINS_WORK/depth/<net>/<name>.npy, height in the units of the network (more = nearer to the camera), and <name>-normals.npy for networks that
give the direction of the surface (x to the right, y down, z to the camera). Every photo is turned into grey first, so that all networks see the same.
The weights come from Hugging Face on the first run, into JOINS_DATA/depth/weights. Needs requirements-depth.txt."""

import argparse, json, time
from pathlib import Path

import cv2, numpy as np, torch
from huggingface_hub import snapshot_download

from common import DATA, WORK

PHOTOS, WEIGHTS, OUT = DATA / "depth/photos", DATA / "depth/weights", WORK / "depth"
EDGE = 40  # black pixels added on each side: the networks see the outline better
DEV = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
# name: (repository, revision, files)
SOURCES = {
    "v2-small": ("depth-anything/Depth-Anything-V2-Small-hf", "5426e4f0f36572d16453bbda7a8389317b1bef99", None),
    "v2-large": ("depth-anything/Depth-Anything-V2-Large-hf", "7581137eff8d4e94f6e796d3baea0e9fa79b22d2", None),
    "da3": ("depth-anything/DA3MONO-LARGE", "f465978e618db8cc79c83b8bbf24964857db1875", None),
    "moge2": ("microsoft/moge-2-vitl-normal", "645fabb53d03bef4aba84af20855c47b5dc0fe50", ["model.pt"]),
    "marigold": (
        "huawei-bayerlab/marigold-v2-0",
        "cdf9810fb690886391a63aec012b5f501064fb0d",
        ["normals/*", "depth/Log-stage2/*", "qwen_text_embeddings/*"],
    ),
    "qwen": ("Qwen/Qwen-Image-Edit-2509", "d3968ef930e841f4c73640fb8afa3b306a78167e", ["transformer/*", "vae/*"]),
}


def weights(name):
    repo, revision, files = SOURCES[name]
    return Path(snapshot_download(repo, revision=revision, allow_patterns=files, local_dir=WEIGHTS / name))


def grey(path):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f"cannot read {path}")
    return cv2.cvtColor(cv2.copyMakeBorder(im, EDGE, EDGE, EDGE, EDGE, cv2.BORDER_CONSTANT), cv2.COLOR_BGR2GRAY)


def back(x, shape, how=cv2.INTER_CUBIC):
    """The answer of a network at the size of the photo, without the added edge."""
    return cv2.resize(x, shape[::-1], interpolation=how)[EDGE:-EDGE, EDGE:-EDGE]


# ---------- networks that look at a photo once ----------
def quick(net):
    """(longest side in pixels, function: picture -> height, normals or None)"""
    mean, std = (torch.tensor(v)[:, None, None] for v in ([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]))
    if net.startswith("v2"):
        from transformers import AutoModelForDepthEstimation

        m = AutoModelForDepthEstimation.from_pretrained(weights(net)).to(DEV).eval()
        return 518 if net == "v2-small" else 1036, lambda x: (m(pixel_values=((x - mean) / std)[None].to(DEV)).predicted_depth[0], None)
    if net == "da3":
        torch.jit.script = getattr(torch.jit, "script", lambda f: f)  # their code still uses it, PyTorch 2.16 has removed it
        import depth_anything_3
        from depth_anything_3.cfg import create_object, load_config
        from safetensors.torch import load_file

        m = create_object(load_config(str(Path(depth_anything_3.__path__[0]) / "configs/da3mono-large.yaml")))
        m.load_state_dict({k.removeprefix("model."): v for k, v in load_file(weights(net) / "model.safetensors").items()})
        m = m.to(DEV).eval()
        return 1036, lambda x: (-m(((x - mean) / std)[None, None].to(DEV))["depth"].squeeze(), None)
    from moge.model.v2 import MoGeModel

    m = MoGeModel.from_pretrained(str(weights(net) / "model.pt")).to(DEV).eval()

    def run(x):
        o = m.infer(x.to(DEV), resolution_level=9, apply_mask=False, use_fp16=False)
        return -o["depth"], o["normal"] * torch.tensor([1.0, 1.0, -1.0], device=o["normal"].device)  # MoGe counts z away from the camera

    return 1036, run


def run_quick(net, files, out):
    longest, run = quick(net)
    for f in files:
        im = grey(f)
        k = longest / max(im.shape)
        h, w = (max(14, round(s * k / 14) * 14) for s in im.shape)
        x = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if h < im.shape[0] else cv2.INTER_CUBIC) / 255.0
        depth, normals = run(torch.tensor(x).float()[None].repeat(3, 1, 1))
        np.save(out / f"{f.stem}.npy", back(depth.float().cpu().numpy(), im.shape).astype("f4"))
        if normals is not None:
            np.save(out / f"{f.stem}-normals.npy", back(normals.float().cpu().numpy(), im.shape, cv2.INTER_LINEAR).astype("f2"))


# ---------- Marigold V2 ----------
def run_marigold(files, out, mode):
    """One step of a large image network (Qwen-Image-Edit with the corrections of Marigold V2). Its 60 layers are read from the disk one after another,
    so it runs in 64 GB of shared memory without rounding the weights further than bfloat16."""
    from diffusers import AutoencoderKLQwenImage, QwenImageEditPipeline as Pipe, QwenImageTransformer2DModel
    from diffusers.models.transformers.transformer_qwenimage import QwenEmbedRope, compute_text_seq_len_from_mask
    from safetensors import safe_open

    base, own, bf = weights("qwen"), weights("marigold"), torch.bfloat16
    index = json.loads((base / "transformer/diffusion_pytorch_model.safetensors.index.json").read_text())["weight_map"]
    parts = {f: safe_open(base / "transformer" / f, "pt") for f in set(index.values())}
    fix = safe_open(own / ("normals" if mode == "normals" else "depth/Log-stage2") / "trainables.safetensors", "pt")
    pairs = {}  # layer: {A, B}, the low-rank corrections
    for k in fix.keys():
        name = k.removeprefix("Diffuser.").replace(".default", "")
        for side in "AB":
            if k.startswith("Diffuser.") and name.endswith(f".lora_{side}.weight"):
                pairs.setdefault(name.removesuffix(f".lora_{side}.weight"), {})[side] = k
    used = set()

    def tensor(name):
        x, layer = parts[index[name]].get_tensor(name).to(DEV, bf), name.removesuffix(".weight")
        if name.endswith(".weight") and layer in pairs:  # rank = alpha, so the factor is 1
            a, b = (fix.get_tensor(pairs[layer][s]).to(DEV).float() for s in "AB")
            used.add(layer)
            x = (x.float() + b @ a).to(bf)
        return x

    def fill(module, name):
        module.load_state_dict({k: tensor(name + k) for k in module.state_dict()}, assign=True)
        return module

    with torch.device("meta"):
        m = QwenImageTransformer2DModel.from_config(json.loads((base / "transformer/config.json").read_text()))
    for n in ("time_text_embed", "txt_norm", "img_in", "txt_in", "norm_out", "proj_out"):
        fill(getattr(m, n), n + ".")
    m.pos_embed = QwenEmbedRope(theta=10000, axes_dim=list(m.config.axes_dims_rope), scale_rope=True)
    vae = AutoencoderKLQwenImage.from_pretrained(base / "vae", torch_dtype=torch.float32).to(DEV).eval()
    decoder = {k[4:]: fix.get_tensor(k).float() for k in fix.keys() if k.startswith("VAE.")}
    if vae.load_state_dict(decoder, strict=False).unexpected_keys:
        raise SystemExit("the decoder of Marigold V2 does not fit this version of diffusers")
    mean, std = (torch.tensor(v, device=DEV).view(1, -1, 1, 1, 1) for v in (vae.config.latents_mean, vae.config.latents_std))
    words = own / "qwen_text_embeddings" / f"qwen_edit_2509_qwen_{'normals_dummy512' if mode == 'normals' else 'depth_realimg512'}"
    embeds, mask = (torch.load(f"{words}_prompt_{k}.pt", weights_only=True)[:1].to(DEV) for k in ("embeds", "mask"))
    text = m.txt_in(m.txt_norm(embeds.to(bf)))
    length, _, mask = compute_text_seq_len_from_mask(text, mask > 0)
    step = torch.full((1,), 499.0, device=DEV, dtype=bf) / 1000
    S = []
    for f in files:
        im = grey(f)
        k = 1024 / max(im.shape)
        h, w = (round(s * k / 16) * 16 for s in im.shape)
        x = cv2.resize(np.repeat(im[..., None], 3, 2), (w, h), interpolation=cv2.INTER_AREA) / 127.5 - 1
        z = (vae.encode(torch.tensor(x).float().permute(2, 0, 1)[None, :, None].to(DEV)).latent_dist.mode() - mean) / std
        _, c, _, zh, zw = z.shape
        hidden = m.img_in(Pipe._pack_latents(z[:, :, 0], 1, c, zh, zw).to(bf))
        rope = m.pos_embed([[(1, zh // 2, zw // 2)]], max_txt_seq_len=length, device=torch.device(DEV))
        S.append(dict(file=f, shape=im.shape, z=z, hidden=hidden, text=text.clone(), time=m.time_text_embed(step, hidden), rope=rope))
    for i in range(m.config.num_layers):
        block = fill(m.transformer_blocks[i], f"transformer_blocks.{i}.")
        for s in S:
            s["text"], s["hidden"] = block(
                hidden_states=s["hidden"],
                encoder_hidden_states=s["text"],
                encoder_hidden_states_mask=mask,
                temb=s["time"],
                image_rotary_emb=s["rope"],
                joint_attention_kwargs=None,
                modulate_index=None,
            )
        m.transformer_blocks[i] = torch.nn.Identity()
        del block
        if DEV == "mps":
            torch.mps.synchronize()
            torch.mps.empty_cache()
    if used != set(pairs):
        raise SystemExit(f"{len(pairs) - len(used)} corrections of Marigold V2 were not used")
    for s in S:
        zh, zw = s["z"].shape[-2:]
        o = Pipe._unpack_latents(m.proj_out(m.norm_out(s["hidden"], s["time"])), zh * 8, zw * 8, 8).float()
        y = vae.decode((s["z"] - o) * std + mean).sample[0, :, 0].float().cpu().numpy().transpose(1, 2, 0)
        y, name = back(y, s["shape"]), s["file"].stem
        if mode == "normals":
            y /= np.linalg.norm(y, axis=2, keepdims=True) + 1e-6
            np.save(out / f"{name}-normals.npy", (y * [1, -1, 1]).astype("f2"))  # the network counts y upwards
        else:
            np.save(out / f"{name}.npy", (-y.mean(2)).astype("f4"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--net", required=True, choices=[k for k in SOURCES if k != "qwen"])
    ap.add_argument("names", nargs="*")
    a = ap.parse_args()
    files = [PHOTOS / f"{n}.png" for n in a.names] or sorted(PHOTOS.glob("*.png"))
    if not files:
        raise SystemExit(f"no photos in {PHOTOS}")
    out, t = OUT / a.net, time.time()
    out.mkdir(parents=True, exist_ok=True)
    with torch.no_grad():
        if a.net == "marigold":
            for mode in ("depth", "normals"):
                run_marigold(files, out, mode)
        else:
            run_quick(a.net, files, out)
    print(f"{a.net}: {len(files)} photos, {time.time() - t:.0f} s with loading, in {out}")
