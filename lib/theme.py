"""Neutral, light-only chart styling."""
NEUTRAL_SEQ = [
    "#64748b", "#94a3b8", "#475569", "#cbd5e1",
    "#334155", "#a8a29e", "#6b7280", "#78716c",
]
BAR = "#64748b"


def style(fig, *, legend: bool = False):
    """Use a restrained white canvas with slate typography and subtle gridlines."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Arial, sans-serif", color="#263442", size=12),
        showlegend=legend,
        margin=dict(l=12, r=12, t=48, b=12),
    )
    fig.update_xaxes(gridcolor="#edf0f3", zerolinecolor="#d9e0e7", linecolor="#d9e0e7")
    fig.update_yaxes(gridcolor="#edf0f3", zerolinecolor="#d9e0e7", linecolor="#d9e0e7")
    return fig
