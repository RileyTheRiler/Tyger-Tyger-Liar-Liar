import React, { useEffect, useRef } from 'react';
import './VHSEffect.css';

const VHSEffect = React.memo(({ active, mentalLoad = 0, attention = 0, disorientation = false, instability = false }) => {
    const glitchRef = useRef(null);
    const noiseRef = useRef(null);
    const trackingRef = useRef(null);
    const tapeCounterRef = useRef(null);

    // Keep latest props in a ref to access them inside the animation loop
    // without triggering re-initialization of the effect/loop.
    const propsRef = useRef({ active, mentalLoad, attention, disorientation, instability });

    useEffect(() => {
        propsRef.current = { active, mentalLoad, attention, disorientation, instability };
    }, [active, mentalLoad, attention, disorientation, instability]);

    useEffect(() => {
        let animationFrameId;
        let lastTime = 0;
        let tapeTimer = 0;

        const animate = (time) => {
            const { active, mentalLoad, attention, disorientation, instability } = propsRef.current;

            // Effect increases frequency with stress
            const baseInterval = instability ? 30 : (disorientation ? 80 : 150);

            if (time - lastTime > baseInterval) {
                lastTime = time;

                const loadFactor = mentalLoad / 100.0;
                const attentionFactor = (attention || 0) / 100.0;

                const stressNoise = loadFactor * 0.6;
                const attentionGlitch = attentionFactor * 25;
                const majorGlitch = Math.random() < (loadFactor * 0.1) ? 50 : 0;

                const glitchOffset = (Math.random() * (5 + attentionGlitch + majorGlitch)) - (2.5 + attentionGlitch / 2);
                const noiseOpacity = 0.05 + stressNoise + (Math.random() * 0.1);
                const trackingPos = (Math.random() * attentionFactor * 10);

                if (glitchRef.current) {
                    let transform = `translateX(${glitchOffset.toFixed(2)}px)`;

                    if (mentalLoad > 90) {
                        glitchRef.current.style.filter = 'grayscale(1) contrast(1.5) brightness(0.8)';
                        const scale = 1 + Math.random() * 0.05;
                        transform += ` scale(${scale.toFixed(3)})`;
                    } else {
                        glitchRef.current.style.filter = '';
                    }

                    glitchRef.current.style.transform = transform;
                    glitchRef.current.style.opacity = active ? (0.5 + (mentalLoad / 200)).toFixed(2) : '0.2';
                }

                if (noiseRef.current) {
                    noiseRef.current.style.opacity = noiseOpacity.toFixed(2);
                }

                if (trackingRef.current) {
                    trackingRef.current.style.top = `${(10 + trackingPos).toFixed(2)}%`;
                }
            }

            // Tape Counter Logic (update every 500ms for that retro flicker feel)
            if (time - tapeTimer > 500) {
                tapeTimer = time;
                if (tapeCounterRef.current) {
                    const randomSec = Math.floor(Math.random() * 60).toString().padStart(2, '0');
                    tapeCounterRef.current.textContent = `SP 0:00:${randomSec}`;
                }
            }

            animationFrameId = requestAnimationFrame(animate);
        };

        animationFrameId = requestAnimationFrame(animate);

        return () => cancelAnimationFrame(animationFrameId);
    }, []);

    return (
        <div className={`vhs-container active ${instability ? 'instability-panic' : ''}`}>
            <div className="scanlines"></div>
            <div className="static-noise" ref={noiseRef}></div>
            <div className="tracking-bar" ref={trackingRef}></div>
            <div className="glitch-overlay" ref={glitchRef}>
            </div>

            {/* OSD (On Screen Display) - Reactive text */}
            <div className="vhs-osd">
                <span className="play-text">{disorientation ? "ERR: LOSS" : "PLAY"}</span>
                <span className="tape-counter" ref={tapeCounterRef}>SP 0:00:00</span>
            </div>
        </div>
    );
});

export default VHSEffect;
