<p align="right"><strong>English</strong> | <a href="README.ar.md">العربية</a></p>

# DeloCar Vehicles Library

Standardized transparent studio vehicle image library (`WebP`) for the **DeloCar** Android launcher, organized by **Brand -> Model -> Generation (Years)** and served directly via GitHub and jsDelivr CDN without requiring an API key.

- Includes **113 base vehicles** adapted from [dobbygl/allbrands-api](https://github.com/dobbygl/allbrands-api) under `CC-BY-4.0`.
- Any new vehicle or generation added and pushed to this repository becomes available in **DeloCar** automatically without requiring an APK update.

## Adding a New Vehicle or Generation

### 1. Install Tools (One-Time Setup)
```bash
pip install -r tools/requirements.txt
# Optional: automatic background removal
pip install rembg
# Optional: convert a real photo into the unified white studio style using Gemini
pip install google-genai
```

### 2. Add a Single Vehicle
Place the vehicle image in `inbox/`, then run:
```bash
# Convert a photo to studio style and remove background:
set GEMINI_API_KEY=your_key_here
python tools/add_car.py inbox/accord.jpg --brand honda --model accord --years 2008-2012 --ai --remove-bg

# Or if the image is ready and only needs background removal and WebP conversion:
python tools/add_car.py inbox/accord.png --brand honda --model accord --years 2008-2012 --remove-bg
```

### 3. Batch Import
Name images inside `inbox/` using this pattern:
```text
inbox/honda__accord__2008-2012.jpg
inbox/toyota__camry__2012-2017.jpg
inbox/toyota__land-cruiser__2016-2021.jpg
```
Then run:
```bash
python tools/add_car.py --batch --ai --remove-bg
```

### 4. Push to GitHub
```bash
git add cars index.json
git commit -m "feat: add new vehicle generations"
git push
```
Once pushed, **DeloCar** picks up the new vehicles automatically.

## License

Base illustrative images are licensed under [CC BY 4.0](LICENSE).
