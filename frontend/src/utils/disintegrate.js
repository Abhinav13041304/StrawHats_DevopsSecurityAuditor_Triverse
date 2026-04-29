import html2canvas from 'html2canvas';

/**
 * Disintegrate effect that IMPLODES particles toward viewport center,
 * creating a seamless transition into the scan progress page.
 */
export async function disintegrate(element) {
  return new Promise(async (resolve) => {
    const rect = element.getBoundingClientRect();

    const canvas = await html2canvas(element, {
      backgroundColor: null,
      useCORS: true,
      scale: 0.5,
    });

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    const originalData = ctx.getImageData(0, 0, width, height);

    const layerCount = 14;
    const canvasArr = [];
    const ctxArr = [];

    // Calculate offset from element center to viewport center
    const viewCX = window.innerWidth / 2;
    const viewCY = window.innerHeight / 2;
    const elCX = rect.left + rect.width / 2;
    const elCY = rect.top + rect.height / 2;
    const toCenterX = viewCX - elCX;
    const toCenterY = viewCY - elCY;

    for (let i = 0; i < layerCount; i++) {
      const c = document.createElement('canvas');
      c.width = width;
      c.height = height;
      c.style.position = 'fixed';
      c.style.left = `${rect.left}px`;
      c.style.top = `${rect.top}px`;
      c.style.width = `${rect.width}px`;
      c.style.height = `${rect.height}px`;
      c.style.pointerEvents = 'none';
      c.style.zIndex = '9999';
      const dur = 0.8 + i * 0.08;
      c.style.transition = `transform ${dur}s cubic-bezier(0.4, 0, 0.2, 1), opacity ${dur}s ease-in, filter ${dur}s ease-out`;

      document.body.appendChild(c);
      canvasArr.push(c);
      ctxArr.push(c.getContext('2d'));
    }

    // Distribute pixels across layers
    const pixelDataArray = Array.from({ length: layerCount }, () =>
      ctx.createImageData(width, height)
    );

    for (let x = 0; x < width; x++) {
      for (let y = 0; y < height; y++) {
        const idx = (y * width + x) * 4;
        if (originalData.data[idx + 3] === 0) continue;

        const normalizedX = x / width;
        const noise = Math.random();
        const layerIndex = Math.floor(
          layerCount * (normalizedX * 0.5 + noise * 0.5)
        );
        const finalLayer = Math.min(layerCount - 1, Math.max(0, layerIndex));

        for (let c = 0; c < 4; c++) {
          pixelDataArray[finalLayer].data[idx + c] = originalData.data[idx + c];
        }
      }
    }

    // Hide original element
    element.style.transition = 'opacity 0.2s';
    element.style.opacity = '0';

    // Animate each layer — IMPLODE toward the viewport center
    canvasArr.forEach((c, index) => {
      ctxArr[index].putImageData(pixelDataArray[index], 0, 0);

      requestAnimationFrame(() => {
        setTimeout(() => {
          // Converge toward center with slight spread
          const spread = 80 - index * 4;
          const tx = toCenterX + (Math.random() - 0.5) * spread;
          const ty = toCenterY + (Math.random() - 0.5) * spread;

          c.style.transform = `translate(${tx}px, ${ty}px) scale(${0.03 + Math.random() * 0.08})`;
          c.style.opacity = '0';
          c.style.filter = `blur(${2 + index * 0.5}px)`;
        }, 40 * index);
      });
    });

    // Cleanup after all animations complete
    setTimeout(() => {
      canvasArr.forEach((c) => c.remove());
      resolve();
    }, 1800);
  });
}
