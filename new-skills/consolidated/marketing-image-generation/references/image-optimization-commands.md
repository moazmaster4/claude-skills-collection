# Image Optimization Commands

CLI recipes backing the optimization checklist in the parent skill. Verify each tool is installed
before running (`cwebp`, ImageMagick's `mogrify`/`convert`, `jpegoptim`, `curl`).

## Convert a single image to WebP

```bash
# cwebp — quality 80 is a good photo default (75–85 range)
cwebp -q 80 input.png -o output.webp

# near-lossless for screenshots / UI captures (crisp text)
cwebp -near_lossless 60 input.png -o output.webp
```

## Batch convert a directory

```bash
# ImageMagick: every PNG in the folder -> WebP at quality 80
mogrify -format webp -quality 80 *.png

# preserve originals by writing into a subfolder
mkdir -p webp && mogrify -path webp -format webp -quality 80 *.png
```

## Optimize JPEGs in place

```bash
# cap quality at 80 and strip metadata (EXIF, comments)
jpegoptim --max=80 --strip-all *.jpg

# see the savings without changing anything
jpegoptim --max=80 --strip-all --no-act *.jpg
```

## Resize to actual display size

```bash
# never serve a 4000px image in an 800px container
# ImageMagick: fit within a box, keep aspect ratio
convert input.jpg -resize 1600x1600\> -quality 80 output.jpg

# shrink to exactly the container width, 2x for retina
convert input.jpg -resize 1600 -quality 82 output.jpg
```

## Composite a logo in post-processing (Rule E)

```bash
# place logo.png in the bottom-right with a margin
convert base.jpg logo.png -gravity southeast -geometry +24+24 -composite out.jpg
```

## Audit the images a page actually loads

```bash
# list image sources referenced by a page
curl -s https://yoursite.com | grep -oE 'src="[^"]+\.(jpg|jpeg|png|webp|avif)"' | sort -u | head -40

# then weigh them
curl -sI https://yoursite.com/og/hero.jpg | grep -i content-length
```

## Verification checklist

- [ ] Output byte size is under the target (heroes/OG: < 200 KB typical)
- [ ] Displayed dimensions match the container — no upscaling at runtime
- [ ] `width` and `height` attributes are set in the markup (prevents CLS)
- [ ] Below-the-fold images carry `loading="lazy"`
- [ ] Alt text is descriptive and not keyword-stuffed
- [ ] Previewed at mobile scale — small text is still legible
