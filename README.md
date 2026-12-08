# F1 Race Data Portfolio

An interactive Formula 1 telemetry and tyre-strategy dashboard built with **Streamlit** and **FastF1**.

## Features

- Load a Formula 1 session by season, Grand Prix, and session type
- Compare fastest-lap telemetry for multiple drivers
- Explore speed, throttle, and braking traces
- Inspect stint and tyre-compound summaries
- Browse structured lap data

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with:

```powershell
.venv\Scripts\activate
```

## Deploy with Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open Streamlit Community Cloud and connect the repository.
3. Set the main file to `app.py`.
4. Deploy.

## Data and limitations

FastF1 provides the telemetry and timing data used by the app. Availability can vary by season and session. The stint and compound calculations are exploratory and should not be treated as a complete race-strategy model.

## License

The portfolio code is released under the [MIT License](LICENSE).
