"use client";

import React, { useMemo } from "react";

type LogoItem = {
  name: string;
  file: string;
  top: number;
  left: number;
  size: number;
  opacity: number;
  duration: number;
  delay: number;
  drift: "up" | "down" | "left" | "right" | "diag" | "static";
  amp: number;
  driftX: number;
  driftY: number;
  rot: number;
};

const LOGO_FILES = [
  "google.svg","amazon.svg","microsoft.svg","apple.svg","meta.svg","netflix.svg","adobe.svg","uber.svg",
  "nvidia.svg","salesforce.svg","infosys.svg","tcs.svg","wipro.svg","accenture.svg","goldman-sachs.svg",
  "atlassian.svg","stripe.svg","paypal.svg","oracle.svg","ibm.svg","samsung.svg","intel.svg","qualcomm.svg",
  "flipkart.svg","airbnb.svg","spotify.svg","deloitte.svg","uber-eats.svg"
];

function mulberry32(seed: number) {
  return function () {
    let t = (seed += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function buildLogos(seed: number, count: number): LogoItem[] {
  const rand = mulberry32(seed);
  const drifts: LogoItem["drift"][] = ["up", "down", "left", "right", "diag", "static"];
  const items: LogoItem[] = [];

  // Predefined zones to ensure distribution and avoid clustering in center content area.
  const zones = [
    { x: [3, 18], y: [8, 22] },
    { x: [20, 35], y: [6, 18] },
    { x: [38, 52], y: [8, 20] },
    { x: [58, 72], y: [6, 18] },
    { x: [75, 92], y: [8, 22] },
    { x: [4, 16], y: [28, 42] },
    { x: [78, 94], y: [28, 42] },
    { x: [3, 14], y: [48, 62] },
    { x: [82, 95], y: [48, 64] },
    { x: [5, 18], y: [68, 84] },
    { x: [20, 35], y: [74, 90] },
    { x: [38, 52], y: [78, 92] },
    { x: [56, 70], y: [74, 90] },
    { x: [76, 93], y: [70, 86] },
    { x: [18, 30], y: [30, 42] },
    { x: [65, 78], y: [32, 44] },
    { x: [24, 36], y: [52, 64] },
    { x: [60, 74], y: [54, 66] },
    { x: [44, 56], y: [28, 38] },
    { x: [44, 56], y: [62, 72] },
    { x: [8, 20], y: [88, 94] },
    { x: [84, 96], y: [88, 94] },
    { x: [30, 42], y: [14, 24] },
    { x: [58, 68], y: [14, 24] },
    { x: [10, 22], y: [58, 68] },
    { x: [72, 86], y: [58, 68] },
    { x: [33, 45], y: [86, 94] },
    { x: [55, 67], y: [86, 94] },
  ];

  for (let i = 0; i < count; i++) {
    const file = LOGO_FILES[i % LOGO_FILES.length];
    const zone = zones[i % zones.length];
    const left = zone.x[0] + rand() * (zone.x[1] - zone.x[0]);
    const top = zone.y[0] + rand() * (zone.y[1] - zone.y[0]);
    const size = 28 + Math.floor(rand() * 34); // 28-62px
    const opacity = 0.05 + rand() * 0.055; // ~0.05-0.105
    const drift = drifts[Math.floor(rand() * drifts.length)];
    const duration = 22 + rand() * 20; // 22-42s
    const delay = rand() * -20; // negative for desync
    const amp = 10 + rand() * 14; // 10-24px
    const driftX = 4 + rand() * 10;
    const driftY = 4 + rand() * 10;
    const rot = -2 + rand() * 4;

    items.push({
      name: file.replace(".svg", ""),
      file,
      top,
      left,
      size,
      opacity,
      duration,
      delay,
      drift,
      amp,
      driftX,
      driftY,
      rot,
    });
  }
  return items;
}

export function FloatingLogos() {
  const logos = useMemo(() => buildLogos(20260411, 28), []);

  return (
    <div className="floating-logos-root" aria-hidden="true">
      {/* Soft fade mask to preserve text readability in the central hero area */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 55% 45% at 50% 35%, rgba(7,24,45,0.35) 0%, rgba(7,24,45,0.0) 70%)",
        }}
      />
      {logos.map((logo, idx) => {
        const animClass =
          logo.drift === "static" ? "float-static" : `float-${logo.drift}`;
        return (
          <div
            key={`${logo.name}-${idx}`}
            className={`floating-logo-item ${animClass}`}
            style={{
              top: `${logo.top}%`,
              left: `${logo.left}%`,
              width: `${logo.size}px`,
              height: `${Math.max(18, Math.round(logo.size * 0.42))}px`,
              opacity: logo.opacity,
              // CSS custom properties for animation
              ["--dur" as any]: `${logo.duration}s`,
              ["--amp" as any]: `${logo.amp}px`,
              ["--drift-x" as any]: `${logo.driftX}px`,
              ["--drift-y" as any]: `${logo.driftY}px`,
              ["--rot" as any]: `${logo.rot}deg`,
              animationDelay: `${logo.delay}s`,
            }}
          >
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={`/logos/${logo.file}`} alt="" loading="lazy" draggable={false} />
          </div>
        );
      })}
      {/* Bottom fade for smooth transition into content */}
      <div
        className="absolute inset-x-0 bottom-0 h-40"
        style={{
          background: "linear-gradient(to top, rgba(7,24,45,0.55), rgba(7,24,45,0))",
        }}
      />
    </div>
  );
}

export default FloatingLogos;
