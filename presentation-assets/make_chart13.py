"""chart13: the proposal + body of work, one-glance hero chart."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
INK="#24292f"; MUT="#57606a"; BLUE="#1f6feb"; GREEN="#1a7f37"; RED="#cf222e"; GOLD="#b07d00"
fig, ax = plt.subplots(figsize=(12.5, 6.6)); ax.axis("off"); fig.patch.set_facecolor("white")
ax.set_xlim(0,12.5); ax.set_ylim(0,6.6)
ax.text(6.25, 6.3, "THE PROPOSAL — and the evidence behind every line of it", ha="center", fontsize=16, weight="bold", color=INK)

# Left: the proposal
ax.add_patch(plt.Rectangle((0.15,2.5), 3.7, 3.35, facecolor="#f6f8fa", edgecolor=GREEN, lw=2.2))
ax.text(2.0, 5.55, "WHAT WE PROPOSE", ha="center", fontsize=11.5, weight="bold", color=GREEN)
ax.text(2.0, 4.35, "Continuous passive quantum\nmagnetic monitoring at critical\npipeline locations — feeding\ndirectly into operator decisions:\nwhen to inspect, when to repair,\nhow long between reassessments", ha="center", fontsize=10.5, color=INK)
ax.text(2.0, 2.78, "Decision-integrated sensing,\nNOT quantum computing for chemistry", ha="center", fontsize=9.5, weight="bold", color=GOLD)

# Middle: evidence pillars
ax.add_patch(plt.Rectangle((4.15,2.5), 4.1, 3.35, facecolor="#f6f8fa", edgecolor=BLUE, lw=2.2))
ax.text(6.2, 5.55, "WHY IT CAN BE BELIEVED", ha="center", fontsize=11.5, weight="bold", color=BLUE)
pillars = [
    ("Engineering chain validated", "HELPR repro 0.991 | B31G dev 0.012%"),
    ("End-to-end demo executed", "382-day median lead time = 4.2x requirement"),
    ("Statistics, not anecdotes", "4096 Monte-Carlo trials, false-alarm 5%"),
    ("Quantum stack really runs", "qBraid cloud job IDs, cost 0, dev 0.0055"),
    ("Chemistry measured honestly", "shot noise 10.4 mHa vs 0.0004 mHa ideal VQE"),
]
for i,(t,v) in enumerate(pillars):
    y = 5.05 - i*0.52
    ax.text(4.32, y, t, fontsize=9.8, weight="bold", color=INK, va="center")
    ax.text(4.32, y-0.22, v, fontsize=9.0, color=MUT, va="center")

# Right: verdicts
ax.add_patch(plt.Rectangle((8.55,2.5), 3.8, 3.35, facecolor="#f6f8fa", edgecolor=MUT, lw=2.2))
ax.text(10.45, 5.55, "WHAT THE EVIDENCE RULED OUT", ha="center", fontsize=11.5, weight="bold", color=MUT)
ax.text(10.45, 4.85, "REFUTED: quantum computing\nfor pipeline integrity decisions", ha="center", fontsize=10.5, weight="bold", color=RED)
ax.text(10.45, 4.15, "passivation chemistry: no decision flips\ntrap energies: sensitive window 0.4-0.55 eV,\nreal steels sit below it", ha="center", fontsize=9, color=MUT)
ax.text(10.45, 3.35, "OPEN: quantum optical\nleak sensing (modest niche)", ha="center", fontsize=10, color=GOLD)
ax.text(10.45, 2.85, "REFUTED: pulsed DD sensing\n(wrong spectrum — exact proof)", ha="center", fontsize=9.5, color=RED)

# Bottom strip: the journey
ax.add_patch(plt.Rectangle((0.15,0.35), 12.2, 1.6, facecolor="#fff8e6", edgecolor=GOLD, lw=1.5))
ax.text(6.25, 1.68, "THE WORK, end to end — every artifact reproducible from the repository", ha="center", fontsize=11, weight="bold", color=INK)
steps = ["PHMSA 2010-2025\nexposure rates", "lab digitization\nX52/X65/L360/X70", "Bayesian\ndegradation fits", "acceptance-tested\nHELPR + B31G", "decision-relevance\ninversion Gates A/B", "quantum chain:\nspin scan+VQE", "qBraid cloud\nexecution", "sensor-to-decision\nintegration demo"]
for i,s in enumerate(steps):
    x = 0.85 + i*1.52
    ax.text(x, 0.95, s, ha="center", fontsize=8.6, color=INK)
    if i < len(steps)-1: ax.text(x+0.76, 0.95, ">", ha="center", fontsize=11, color=GOLD, weight="bold")
fig.tight_layout(); fig.savefig("presentation-assets/chart13_proposal.png", dpi=160, facecolor="white")
print("chart13 done")
