import React, { useEffect, useRef } from 'react';
import './VHSEffect.css';

const VHSEffect = ({ active, mentalLoad = 0, attention = 0, disorientation = false, instability = false }) => {
    // Refs for DOM elements
    const noiseRef = useRef(null);
    const trackingRef = useRef(null);
    const glitchRef = useRef(null);
    const counterRef = useRef(null);

    // Refs for logic to avoid re-renders
    const propsRef = useRef({ mentalLoad, attention, disorientation, instability, active });
    const lastUpdateRef = useRef(0);
    const requestRef = useRef();

    // Update propsRef whenever props change
    useEffect(() => {
        propsRef.current = { mentalLoad, attention, disorientation, instability, active };
    }, [mentalLoad, attention, disorientation, instability, active]);

    useEffect(() => {
        const animate = (time) => {
            const { mentalLoad, attention, disorientation, instability, active } = propsRef.current;

            // Frequency control
            const baseInterval = instability ? 30 : (disorientation ? 80 : 150);

            if (time - lastUpdateRef.current > baseInterval) {
                lastUpdateRef.current = time;

                // Calculations
                const loadFactor = mentalLoad / 100.0;
                const attentionFactor = (attention || 0) / 100.0;

                const stressNoise = loadFactor * 0.6;
                const attentionGlitch = attentionFactor * 25; // Large tracking jumps

                // Random major glitch chance increases with load
                const majorGlitch = Math.random() < (loadFactor * 0.1) ? 50 : 0;

                const glitchOffset = (Math.random() * (5 + attentionGlitch + majorGlitch)) - (2.5 + attentionGlitch / 2);
                const noiseOpacity = 0.05 + stressNoise + (Math.random() * 0.1);
                const trackingPos = (Math.random() * attentionFactor * 10); // Vertical tracking jitter

                // Apply to DOM directly
                if (noiseRef.current) {
                    noiseRef.current.style.opacity = noiseOpacity;
                }

                if (trackingRef.current) {
                    trackingRef.current.style.top = `${10 + trackingPos}%`;
                }

                if (glitchRef.current) {
                    let transform = `translateX(${glitchOffset}px)`;
                    let filter = '';

                    // Critical Failure State Style
                    if (mentalLoad > 90) {
                        filter = 'grayscale(1) contrast(1.5) brightness(0.8)';
                        transform += ` scale(${1 + Math.random() * 0.05})`;
                    }

                    glitchRef.current.style.transform = transform;
                    glitchRef.current.style.filter = filter;
                    glitchRef.current.style.opacity = active ? (0.5 + (mentalLoad / 200)) : 0.2;
                }

                if (counterRef.current) {
                    // Preserving chaotic behavior
                    counterRef.current.textContent = `SP 0:00:${Math.floor(Math.random() * 60).toString().padStart(2, '0')}`;
                }
            }

            requestRef.current = requestAnimationFrame(animate);
        };

        requestRef.current = requestAnimationFrame(animate);
        return () => cancelAnimationFrame(requestRef.current);
    }, []); // Loop runs independently, reading from propsRef

    return (
        <div className={`vhs-container active ${instability ? 'instability-panic' : ''}`}>
            <div className="scanlines"></div>
            <div className="static-noise" ref={noiseRef}></div>
            <div className="tracking-bar" ref={trackingRef}></div>
            <div className="glitch-overlay" ref={glitchRef}></div>

            {/* OSD (On Screen Display) - Reactive text */}
            <div className="vhs-osd">
                <span className="play-text">{disorientation ? "ERR: LOSS" : "PLAY"}</span>
                <span className="tape-counter" ref={counterRef}>SP 0:00:00</span>
            </div>
        </div>
    );
};

export default VHSEffect;
