# World Trade & Policy Monitor

A Streamlit application for exploring international trade flows, country data,
trade indicators, sanctions and tariff events.

## Deploy on Streamlit Community Cloud

1. Upload the **contents of this folder** to the root of your GitHub repository.
2. In Streamlit Community Cloud, select the repository and the `main` branch.
3. Set **Main file path** to `streamlit_app.py`.
4. Deploy. The project pins the Python runtime to 3.12 and constrains the core
   data libraries to compatible major versions.

The main application entry point is `streamlit_app.py`. The trade interface is
in `views/trade.py`; its bundled interactive map is in
`assets/trade/index.html`.

## Local run

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

The map loads D3.js and TopoJSON from public CDNs, so those map assets require
an internet connection in the browser. The data explorer and sanctions tables
use the JSON files bundled in `data/`.
