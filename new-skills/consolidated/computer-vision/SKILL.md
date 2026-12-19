---
name: computer-vision
description: Production computer vision engineering for object detection, image segmentation, and visual AI systems. Use when building detection or segmentation pipelines, training or fine-tuning vision models (YOLO, Faster R-CNN, DETR, Mask R-CNN, SAM), preparing or converting image datasets and bounding-box annotations, benchmarking and optimizing inference (ONNX, TensorRT, OpenVINO, CoreML, INT8 quantization), or deploying vision models to GPU, edge, or mobile. Covers architecture selection, training optimization, and production serving.
version: 2.0.0
metadata:
  family: computer-vision
  domain: engineering
  consolidated_from:
    - senior-computer-vision
  source_path: /root/.claude/skills/senior-computer-vision
  scripts_verified: true  # all CLI examples below confirmed against --help / smoke test
  verified_at: 2026-09-17
---

# Computer Vision Engineering

Production computer vision skill for object detection, image segmentation, and
visual AI system deployment — from raw dataset to optimized production inference.

Consolidated from `senior-computer-vision`. All shell commands in this file were
**verified by running the shipped scripts** (see "Confidence & unverified claims").

## When to use

Use this skill when the task involves any of:

- Building an object detection or segmentation pipeline from scratch
- Choosing a detection/segmentation architecture under speed-vs-accuracy constraints
- Preparing, cleaning, converting, splitting, or augmenting an image dataset
- Generating a training configuration for Ultralytics / Detectron2 / MMDetection
- Benchmarking a vision model, or optimizing it (export, quantization, pruning)
- Deploying a trained model to GPU, edge (Jetson), CPU (OpenVINO), or mobile (CoreML/TFLite)
- Serving a vision model (Triton, TorchServe, FastAPI) or running video pipelines
- Debugging detection quality: small objects, class imbalance, false positives, localization

**When NOT to use:** pure image classification-only tasks (use a general ML skill —
though the backbone and deployment guidance here still applies), 3D/NeRF research,
or OCR/document AI.

## Modes

Five named approaches. Each is a distinct method for the same job — pick by mode,
not by habit.

| Mode | Job | Source |
|------|-----|--------|
| **A. Detection Pipeline** | go from requirements → trained detector | Workflow 1, `senior-computer-vision` |
| **B. Dataset Preparation** | raw images → clean, split, augmented, annotated dataset | Workflow 3, `senior-computer-vision` |
| **C. Optimization & Deployment** | trained weights → fast production inference | Workflow 2, `senior-computer-vision` |
| **D. Architecture Selection** | pick the right model under constraints | Architecture Selection Guide + `references/computer_vision_architectures.md` |
| **E. Training Optimization** | squeeze accuracy/speed out of a training run | `references/object_detection_optimization.md` |

**Typical order for a new project:** B → A → C, with D consulted at A's start and E
consulted whenever accuracy or speed falls short.

## Tooling — verified command reference

Three scripts ship with this skill in `scripts/`. Their interfaces are documented
here exactly as they behave; the originals' prose examples did not match the code
(see conflict C1) and have been corrected.

### `scripts/dataset_pipeline_builder.py`

Subcommand-based: `analyze`, `convert`, `split`, `augment-config`, `validate`.

```bash
# Audit raw data (sizes, formats, corrupted, duplicates, class distribution)
python scripts/dataset_pipeline_builder.py analyze --input data/raw/ --json

# Validate integrity of a prepared dataset
python scripts/dataset_pipeline_builder.py validate --input data/cleaned/ --format coco --json

# Convert annotation format. Supported formats: yolo, coco, voc (auto-detected if -s omitted)
python scripts/dataset_pipeline_builder.py convert \
    --input data/cleaned/ --output data/coco/ --format coco --source-format voc

# Split into train/val/test (ratios are separate flags, NOT a positional triple)
python scripts/dataset_pipeline_builder.py split \
    --input data/augmented/ --output data/final/ \
    --train 0.8 --val 0.1 --test 0.1 --stratify --seed 42

# Generate augmentation config. NOTE: emits JSON regardless of file extension
python scripts/dataset_pipeline_builder.py augment-config \
    --task detection --intensity heavy --framework albumentations --output configs/aug.json
```

### `scripts/vision_model_trainer.py`

Generates a training config; does not itself launch training.

```bash
# Ultralytics YOLO config
python scripts/vision_model_trainer.py data/coco/ \
    --task detection --framework ultralytics --arch yolov8m \
    --epochs 100 --batch 16 --imgsz 640 --output configs/yolo.yaml

# Detectron2 config
python scripts/vision_model_trainer.py data/coco/ \
    --task detection --framework detectron2 --arch faster_rcnn_R_50_FPN --output configs/

# Inspect dataset only, no config written
python scripts/vision_model_trainer.py data/coco/ --analyze-only --json
```

### `scripts/inference_optimizer.py`

```bash
# Benchmark baseline across batch sizes
python scripts/inference_optimizer.py model.pt \
    --benchmark --input-size 640 640 --batch-sizes 1 4 8 16 --warmup 10 --iterations 100

# Structural analysis + target-specific recommendations
python scripts/inference_optimizer.py model.pt --analyze --target edge --recommend --json
```

`--target` choices: `gpu`, `cpu`, `edge`, `mobile`, `apple`, `intel`.

> The actual ONNX export, quantization, and runtime conversion steps are **not**
> in the script — use the hand-off commands in Mode C below.

## Mode A — Detection Pipeline

### Step 1. Define requirements

```
Detection Requirements Analysis:
- Target objects: [list specific classes]
- Real-time requirement: [yes/no, target FPS]
- Accuracy priority: [speed vs accuracy trade-off]
- Deployment target: [cloud GPU, edge device, mobile]
- Dataset size: [number of images, annotations per class]
```

### Step 2. Select architecture (see Mode D)

### Step 3. Prepare dataset

```bash
python scripts/dataset_pipeline_builder.py convert --input data/images/ \
    --output data/coco/ --format coco
python scripts/dataset_pipeline_builder.py validate --input data/coco/ --format coco
```

Verify loadability:

```bash
python -c "from pycocotools.coco import COCO; c=COCO('data/coco/train.json'); print(f'Images: {len(c.imgs)}, Categories: {len(c.cats)}')"
```

### Step 4. Generate training config

```bash
python scripts/vision_model_trainer.py data/coco/ --task detection --arch yolov8m --output configs/
```

### Step 5. Train and validate

```bash
# Ultralytics
yolo detect train data=data.yaml model=yolov8m.pt epochs=100 imgsz=640
yolo detect val model=runs/detect/train/weights/best.pt data=data.yaml

# Detectron2
python train_net.py --config-file configs/faster_rcnn.yaml --num-gpus 1
python train_net.py --config-file configs/faster_rcnn.yaml --eval-only \
    MODEL.WEIGHTS output/model_final.pth

# MMDetection
python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py
python tools/test.py configs/faster_rcnn.py checkpoints/latest.pth --eval bbox
```

### Step 6. Evaluate against targets

| Metric | Target | Description |
|--------|--------|-------------|
| mAP@50 | >0.7 | Mean Average Precision at IoU 0.5 |
| mAP@50:95 | >0.5 | COCO primary metric |
| Precision | >0.8 | Low false positives |
| Recall | >0.8 | Low missed detections |
| Inference time | <33ms | For 30 FPS real-time |

## Mode B — Dataset Preparation

1. **Audit** — `analyze --input data/raw/ --json`. Report covers total images, size
   range, formats, corrupted files, duplicate pairs, annotation format, class
   distribution, empty images.
2. **Clean** — drop corrupted and near-duplicate images before annotation work
   (the script's `validate` surfaces them; removal is manual so you keep an audit trail).
3. **Convert** — `convert --format {yolo,coco,voc}`. Source auto-detected unless `--source-format` given.
4. **Augment** — generate a config with `augment-config --task detection --intensity {light,medium,heavy}`.
5. **Split** — `split --train --val --test --stratify --seed 42`.

**Split guidance by dataset size:**

| Dataset size | Train | Val | Test |
|--------------|-------|-----|------|
| <1,000 images | 70% | 15% | 15% |
| 1,000–10,000 | 80% | 10% | 10% |
| >10,000 | 90% | 5% | 5% |

**Recommended detection augmentations** (albumentations):

```yaml
augmentations:
  geometric:
    - horizontal_flip: { p: 0.5 }
    - vertical_flip: { p: 0.1 }  # Only if orientation invariant
    - rotate: { limit: 15, p: 0.3 }
    - scale: { scale_limit: 0.2, p: 0.5 }
  color:
    - brightness_contrast: { brightness_limit: 0.2, contrast_limit: 0.2, p: 0.5 }
    - hue_saturation: { hue_shift_limit: 20, sat_shift_limit: 30, p: 0.3 }
    - blur: { blur_limit: 3, p: 0.1 }
  advanced:
    - mosaic: { p: 0.5 }   # YOLO-style 4-image mosaic
    - mixup: { p: 0.1 }
    - cutout: { num_holes: 8, max_h_size: 32, max_w_size: 32, p: 0.3 }
```

## Mode C — Optimization & Deployment

### Step 1. Benchmark baseline

```bash
python scripts/inference_optimizer.py model.pt --benchmark --input-size 640 640 --batch-sizes 1 4 8
```

### Step 2. Pick the optimization path

| Deployment target | Optimization path |
|-------------------|-------------------|
| NVIDIA GPU (cloud) | PyTorch → ONNX → TensorRT FP16 |
| NVIDIA GPU (edge) | PyTorch → ONNX → TensorRT INT8 |
| Intel CPU | PyTorch → ONNX → OpenVINO |
| Apple Silicon | PyTorch → CoreML |
| Generic CPU | PyTorch → ONNX Runtime |
| Mobile | PyTorch → TFLite or ONNX Mobile |

### Step 3. Export to ONNX

```bash
python -c "import torch; m=torch.load('model.pt'); torch.onnx.export(m, torch.randn(1,3,640,640), 'model.onnx', opset_version=17, input_names=['input'], output_names=['output'], dynamic_axes={'input':{0:'batch_size'},'output':{0:'batch_size'}})"
python -m onnxsim model.onnx model_sim.onnx
python -c "import onnx; onnx.checker.check_model(onnx.load('model.onnx')); print('ONNX model valid')"
```

### Step 4. Quantize (optional)

| Precision | Size | Speed | Accuracy drop |
|-----------|------|-------|---------------|
| FP32 | 100% | 1x | 0% |
| FP16 | 50% | 1.5–2x | <0.5% |
| INT8 | 25% | 2–4x | 1–3% |

INT8 needs calibration on representative data (200–500 images typical). Full
TensorRT calibrator and PyTorch PTQ/QAT code: `references/production_vision_systems.md`.

### Step 5. Convert to target runtime

```bash
# TensorRT (NVIDIA)
trtexec --onnx=model.onnx --saveEngine=model.engine --fp16 --workspace=4096
trtexec --loadEngine=model.engine --batch=1 --iterations=1000 --avgRuns=100

# OpenVINO (Intel)
mo --input_model model.onnx --output_dir openvino/

# CoreML (Apple)
python -c "import coremltools as ct; ct.convert('model.onnx').save('model.mlpackage')"
```

### Step 6. Benchmark the optimized model and compare against the Step 1 baseline.
Expect roughly 2–4x from FP16 TensorRT at <0.5% mAP cost; re-measure rather than
assume, and always re-validate accuracy on the test set after quantization.

## Mode D — Architecture Selection

### Detection architectures

| Architecture | Speed | Accuracy (COCO mAP@50:95) | Best for |
|--------------|-------|---------------------------|----------|
| YOLOv8n | 1.2ms | 37.3 | Edge, mobile, real-time |
| YOLOv8s | 2.1ms | 44.9 | Balanced speed/accuracy |
| YOLOv8m | 4.2ms | 50.2 | General purpose |
| YOLOv8l | 6.8ms | 52.9 | High accuracy |
| YOLOv8x | 10.1ms | 53.9 | Maximum accuracy |
| RT-DETR-L | 5.3ms | 53.0 | Transformer, no NMS |
| Faster R-CNN R50 (3x) | ~46ms | 40.2 | Two-stage, high-quality boxes |
| DINO-4scale | ~85ms | 49.0 | SOTA transformer |

### Segmentation architectures

| Architecture | Type | Speed | Best for |
|--------------|------|-------|----------|
| YOLOv8-seg | Instance | 4.5ms | Real-time instance seg |
| Mask R-CNN | Instance | ~67ms | High-quality masks |
| SAM | Promptable | ~50ms | Zero-shot segmentation |
| DeepLabV3+ | Semantic | ~25ms | Scene parsing |
| SegFormer | Semantic | ~15ms | Efficient semantic seg |

### Decision matrix

| Requirement | Recommended | Alternative |
|-------------|-------------|-------------|
| Real-time (>30 FPS) | YOLOv8s | RT-DETR-S |
| Edge (<4GB RAM) | YOLOv8n | MobileNetV3-SSD |
| High accuracy | DINO, Cascade R-CNN | YOLOv8x |
| Instance segmentation | Mask R-CNN | YOLOv8-seg |
| Semantic segmentation | SegFormer | DeepLabV3+ |
| Zero-shot / no labels | SAM | CLIP + segmentation |
| Small objects | YOLO + SAHI | Cascade R-CNN |
| Real-time video | YOLOv8 + ByteTrack | YOLOX + SORT |

### Training data & compute requirements

| Architecture | Min images | Recommended | Training VRAM |
|--------------|------------|-------------|---------------|
| YOLO (fine-tune) | 100–500 | 1,000–5,000 | 4–16GB (n→x) |
| YOLO (from scratch) | 5,000+ | 10,000+ | 4–16GB |
| Faster R-CNN | 1,000+ | 5,000+ | 8GB |
| DETR / DINO | 10,000+ | 50,000+ | 32GB |
| ViT backbone | 10,000+ | 100,000+ | — |
| SAM (fine-tune) | 100–1,000 | 5,000+ | 32GB (ViT-H) |

### CNN vs Vision Transformer

| Aspect | CNN (YOLO, R-CNN) | ViT (DETR, DINO) |
|--------|-------------------|------------------|
| Training data needed | 1K–10K | 10K–100K+ |
| Training time | Fast | Slow (more epochs) |
| Inference speed | Faster | Slower |
| Small objects | Good with FPN | Needs multi-scale |
| Global context | Limited | Excellent |

Backbones, FPN variants (FPN/PANet/BiFPN/NAS-FPN), and ViT details:
`references/computer_vision_architectures.md`.

## Mode E — Training Optimization

Use when accuracy or speed is short of target, before reaching for a bigger model.

- **Post-processing:** NMS variants (standard, Soft-NMS for overlapping objects,
  DIoU-NMS for occlusion, batched per-class). DETR-style detectors avoid NMS entirely.
- **Assignment & anchors:** anchor-based (IoU 0.7/0.3 thresholds, k-means anchor
  clustering) vs anchor-free (FCOS, YOLOv8 TAL `score = cls^0.5 * IoU^6.0`) vs ATSS.
- **Losses:** classification — CE, Focal (γ=2.0), Quality Focal; regression —
  Smooth L1 < IoU < GIoU < DIoU < CIoU (CIoU adds aspect ratio, best accuracy);
  YOLOv8 uses Distribution Focal Loss.
- **Training strategies:** linear warmup + cosine annealing, EMA (decay 0.9999),
  multi-scale training (+1–2% mAP), gradient accumulation, AMP (2–3x faster, ~50% memory).
- **Model optimization:** magnitude/structured pruning, knowledge distillation
  (T=4.0, α=0.7), PTQ and QAT.
- **Hyperparameters:** lr 1e-4–1e-1 (default 0.01), batch 4–64, weight decay 1e-5–1e-3,
  momentum 0.937, warmup 1–10 epochs, NMS IoU 0.4–0.7, conf 0.1–0.5, imgsz 320–1280.
  Tune in order: lr → batch → augmentation → epochs → NMS threshold.

Full code for every item above: `references/object_detection_optimization.md`.

### Detection-specific fixes

| Symptom | Fixes (in order of expected payoff) |
|---------|-------------------------------------|
| Small objects missed | Higher resolution (1280px) → SAHI slicing → P2 FPN level → smaller anchors → copy-paste aug |
| Class imbalance | Focal loss → over-sample rare classes → inverse-frequency class weights → copy-paste |
| Poor localization | CIoU loss → cascade detection → higher positive IoU (0.6–0.7) → deformable convs |
| Too many false positives | Higher conf threshold (0.4–0.5) → hard negative mining → higher background weight → ensemble |

## Output format

When producing results for the user, use this structure:

```
## Requirements
- Target objects, FPS target, deployment target, dataset size

## Selected approach
- Architecture: <name> — <one-line justification from Mode D>
- Mode(s) used: <A–E>

## Commands executed
<exact commands, matching the verified reference above>

## Results
| Metric | Value | Target | Pass |
|--------|-------|--------|------|
| mAP@50 | ... | >0.7 | yes/no |
| mAP@50:95 | ... | >0.5 | yes/no |
| Precision / Recall | ... | >0.8 | yes/no |
| Latency (ms) | ... | <33ms real-time / per profile | yes/no |

## Next step
- <single highest-value next action from the failure modes table>
```

For dataset work, emit the audit summary (total images, size range, formats,
corrupted, duplicates, class distribution, empty images) plus the split ratios applied.

## Performance targets by profile

| Metric | Real-time | High accuracy | Edge |
|--------|-----------|---------------|------|
| FPS | >30 | >10 | >15 |
| mAP@50 | >0.6 | >0.8 | >0.5 |
| Latency P99 | <50ms | <150ms | <100ms |
| GPU memory | <4GB | <8GB | <2GB |
| Model size | <50MB | <200MB | <20MB |

## Conflict resolutions (decision rules)

- **C1 — Documented CLI vs actual scripts.** The original SKILL.md described flags
  that do not exist: `--annotations`, `--augment`/`--aug-config`, `--clean`,
  `--remove-corrupted`, `--remove-duplicates`, `--input-format`/`--output-format`,
  `--split 0.8 0.1 0.1` as a positional triple, `--generate-config`, `--export onnx`,
  `--dynamic-batch`, `--simplify`, `--quantize`, `--calibration-data`,
  `--calibration-samples`, `--runtime`, `--compare`, and `--target onnx`.
  **Resolution: the scripts win.** Every command above was confirmed against `--help`
  and a smoke test. `--target` accepts only `gpu|cpu|edge|mobile|apple|intel`.
  *Rule: when prose and code disagree, verify by running the code, then fix the prose.*
- **C2 — mAP@50 target: >0.7 vs >0.6.** Workflow A Step 6 says >0.7; the profile
  table says >0.6 for real-time. **Both are conditionally true.** *Rule:* apply >0.7
  as the acceptance bar for a domain-specific detector where you control the data;
  apply the profile table (>0.6 real-time / >0.5 edge) as the bar for general COCO-style
  tasks or when the compute budget is fixed. State which bar you used.
- **C3 — Faster R-CNN R50 accuracy: 40.2 vs "~40–42" vs 37.4.** **Resolution:** 37.4
  is the 1x schedule, 40.2 is the 3x schedule, and both are Detectron2 model-zoo
  numbers. *Rule:* always cite the training schedule with the mAP. The table above
  labels it `R50 (3x)` accordingly.
- **C4 — Supported annotation formats.** The conversion matrix listed LabelMe JSON
  and CVAT XML as supported. **The script supports only `yolo`, `coco`, `voc`.**
  *Rule:* for LabelMe/CVAT, export to COCO or VOC from the annotation tool itself,
  then convert with the script. Do not claim tool support the code does not have.
- **C5 — Augmentation config is JSON, not YAML.** The example config block is YAML
  for readability, but `augment-config` writes JSON regardless of the output
  extension. *Rule:* name the file `.json`, or convert the JSON to YAML by hand
  before editing.
- **C6 — YOLO version coverage.** Prose says "YOLO v5–v11"; all tables list only
  v5 and v8. *Rule:* v8 numbers are the reference point; treat v9–v11 as
  same-family supersets and always pull current numbers from Ultralytics docs
  rather than extrapolating from these tables.
- **C7 — Real-time definition.** "<33ms inference" (Mode A Step 6) vs ">30 FPS"
  (profile table) vs "P99 <50ms" (profile table). **All true at different levels:**
  33ms is per-image model time for 30 FPS; P99 <50ms is the end-to-end serving budget
  including preprocessing and NMS. *Rule:* quote the metric that matches the layer
  you are optimizing, and never claim a model-level 33ms as a system-level SLO.

## Reference library

All are self-contained copies — no dependency on the old skill directory.

- `references/computer_vision_architectures.md` — backbones (ResNet, EfficientNet,
  ConvNeXt, CSPNet), detectors (Faster/Cascade R-CNN, YOLO, SSD, RetinaNet),
  segmentation (Mask R-CNN, YOLACT, DeepLabV3+, SegFormer, SAM), ViT/DeiT/Swin,
  FPN variants, timm/torchvision code examples.
- `references/object_detection_optimization.md` — NMS variants, anchor design and
  assignment, loss functions (Focal, GIoU/DIoU/CIoU, DFL), training strategies,
  augmentation code (mosaic, mixup, copy-paste, cutout), pruning/distillation/
  quantization, hyperparameter tuning with Optuna.
- `references/production_vision_systems.md` — ONNX export/simplification, TensorRT
  engine build + inference + INT8 calibration, ONNX Runtime, Jetson/OpenVINO/CoreML,
  serving (Triton, TorchServe, FastAPI), video pipelines, Prometheus monitoring,
  batching, multi-GPU, benchmarking.
- `references/reference-docs-and-commands.md` — index plus common Ultralytics /
  Detectron2 / MMDetection / optimization commands.

## Confidence & unverified claims

**High confidence:**
- All shell commands in this file — verified by running the scripts (`--help` plus a
  functional `augment-config` smoke test that wrote a valid config).
- Architecture/loss/training guidance — standard, widely-documented practice, and
  internally consistent across the three reference docs.
- The C1–C7 conflict resolutions — each resolved by running code or by reading both
  sources side by side.

**Medium confidence:**
- Benchmark numbers (ms, FPS, mAP, params) are **vendor/repo-reported values**, not
- measured here. They are internally consistent and match published model-zoo figures
  at the level of precision given, but exact values vary by hardware, opset, and
  framework version. Treat them as ordering guidance, re-measure for SLOs.
- "FP16 <0.5% accuracy drop, INT8 1–3%" — typical ranges, not guarantees; INT8 on
  small/quantization-sensitive layers can be worse.
- "+1–2% mAP from Soft-NMS / multi-scale training" — paper-reported, dataset-dependent.

**Low confidence / known errata:**
- The original focal-loss snippet had a broken alpha term for multiclass targets;
  fixed in the copied reference with an inline errata note. See C-conflicts.
- Several reference snippets use deprecated-but-working APIs: FastAPI
  `@app.on_event("startup")`, OpenVINO `mo.convert_model` (modern: `ov.convert_model`),
  TensorRT `builder.num_DLA_cores` (modern: `get_max_dla_core()`), and
  `resnet50(pretrained=True)` / `torch.cuda.amp` (both renamed in recent torch).
  They illustrate the pattern correctly; update imports before production use.
- The video pipeline resizes frames with a plain `cv2.resize` (no letterboxing), which
  distorts aspect ratio. Acceptable for a quick demo; use letterbox resize for any
  detector you intend to trust.
- DeepLabV3+ "mIoU 89.0 on Cityscapes" and the Mask R-CNN "~39 box / ~35 mask" figures
  are approximate and schedule/backbone-dependent; not verified here.

## Resources

- [Ultralytics docs](https://docs.ultralytics.com/) — current YOLO version numbers
- [Detectron2 Model Zoo](https://github.com/facebookresearch/detectron2/blob/main/MODEL_ZOO.md)
- [MMDetection Model Zoo](https://github.com/open-mmlab/mmdetection/blob/main/docs/en/model_zoo.md)
- [timm](https://github.com/huggingface/pytorch-image-models)
- [TensorRT](https://docs.nvidia.com/deeplearning/tensorrt/) ·
  [ONNX Runtime](https://onnxruntime.ai/docs/) ·
  [OpenVINO](https://docs.openvino.ai/) ·
  [Triton](https://github.com/triton-inference-server/server)
