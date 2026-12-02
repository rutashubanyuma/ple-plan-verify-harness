"""Draws the writeup's Figure 1: the harness architecture.

Usage: uv run --with matplotlib python3 architecture.py  (writes ../figures/fig1_architecture.png)
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures", "fig1_architecture.png")

INK = "#1f2933"
MUTED = "#52606d"
ROLE = "#e6f0fb"
ROLE_EDGE = "#2f6fb5"
ENV = "#f3f4f6"
ENV_EDGE = "#7b8794"
MODEL = "#fdf3e1"
MODEL_EDGE = "#c27c0e"

fig, ax = plt.subplots(figsize=(13, 6.4), dpi=170)
ax.set_xlim(0, 130)
ax.set_ylim(0, 64)
ax.axis("off")


def box(x, y, w, h, title, lines, face, edge, size=10.5):
  ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.6",
                              fc=face, ec=edge, lw=1.4))
  ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="top", fontsize=size + 1,
          fontweight="bold", color=INK)
  ax.text(x + w / 2, y + h - 6.6, "\n".join(lines), ha="center", va="top", fontsize=size - 1.5,
          color=MUTED, linespacing=1.45)


def arrow(x1, y1, x2, y2, label=None, dy=1.4, style="-|>", color=INK, ls="-"):
  ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=13,
                               lw=1.3, color=color, linestyle=ls))
  if label:
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, ha="center", va="bottom", fontsize=8.5,
            color=MUTED)


# Harness frame
ax.add_patch(FancyBboxPatch((2, 14), 82, 46, boxstyle="round,pad=0.4,rounding_size=2",
                            fc="white", ec="#cbd2d9", lw=1.2, ls="--"))
ax.text(4, 58.4, "serve.py  (harness container, egress only to the model)", fontsize=10,
        color=MUTED, va="top")

box(5, 32, 23.5, 21, "1  Planner", ["reads project files", "and task MCP tools", "→ plan: deliverables,",
                                      "paths, method, checks", "read-only, ≤10% of time"], ROLE, ROLE_EDGE)
box(32.5, 32, 23.5, 21, "2  Worker", ["bash · read · write", "+ task MCP tools", "computes with code,",
                                     "writes deliverables", "until 25% time left"], ROLE, ROLE_EDGE)
box(60, 32, 21, 21, "3  Verifier", ["fresh context:", "task, plan, summary", "re-opens every file,",
                                     "recomputes numbers", "→ PASS or gap list"], ROLE, ROLE_EDGE)

arrow(29.1, 42.5, 31.9, 42.5)
arrow(56.6, 42.5, 59.4, 42.5)
ax.plot([70.5, 70.5, 44.25], [31.4, 28.6, 28.6], color=ROLE_EDGE, lw=1.3)
ax.annotate("", xy=(44.25, 31.4), xytext=(44.25, 28.5),
            arrowprops=dict(arrowstyle="-|>", color=ROLE_EDGE, lw=1.3))
ax.text(57.4, 28.0, "gaps → fix round (≤2), while time allows", ha="center", va="top",
        fontsize=8.3, color=ROLE_EDGE)

# Model call layer
box(5, 15.5, 76, 9.5, "", [], "#fbfbfc", "#cbd2d9")
ax.text(43, 23.0, "Agent loop (each role)", ha="center", va="center", fontsize=9.5,
        fontweight="bold", color=INK)
ax.text(43, 20.2, "Claude → native Messages API: cached prefix, append-only history",
        ha="center", va="center", fontsize=8.6, color=INK)
ax.text(43, 17.5, "other models → OpenAI-compatible API, old tool output trimmed",
        ha="center", va="center", fontsize=8.2, color=MUTED)

# Model
box(94, 40, 33, 14, "Model", ["google-cloud/claude-opus-5-5", "high reasoning effort",
                              "~97% of input read from cache"], MODEL, MODEL_EDGE)
arrow(84.8, 23, 93.4, 46, color=MODEL_EDGE, style="<|-|>")
ax.text(87.2, 38, "model\ncalls", fontsize=8.2, color=MODEL_EDGE, ha="center")

# Task container
box(94, 5, 33, 28, "Task container", ["project folder: drawings,", "specs, data, task.md",
                                       "no network", "", "MCP servers: documents,", "sheets, email, CAD"],
    ENV, ENV_EDGE)
arrow(84.8, 19, 93.4, 19, color=ENV_EDGE, style="<|-|>")
ax.text(89.1, 20.2, "exec · files\nMCP", fontsize=8.0, color=ENV_EDGE, ha="center", va="bottom")

ax.text(43, 9.5, "evaluator ⇄ harness over WebSocket: task prompt in, tool requests out,\n"
        "final message back when done", ha="center", va="center", fontsize=8.4, color=MUTED)

ax.text(65, 62.5, "Harness architecture: plan → work → verify, with cached model calls", ha="center",
        fontsize=13.5, fontweight="bold", color=INK)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("wrote", os.path.abspath(OUT))
