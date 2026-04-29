import { useState, useEffect, useRef } from 'react'

/**
 * Hook that animates a number from 0 to the target value.
 */
export function useCountUp(target, duration = 1500) {
  const [value, setValue] = useState(0)
  const startTime = useRef(null)
  const rafId = useRef(null)

  useEffect(() => {
    if (target === 0) { setValue(0); return }

    startTime.current = performance.now()

    function animate(now) {
      const elapsed = now - startTime.current
      const progress = Math.min(elapsed / duration, 1)
      // Ease-out cubic
      const eased = 1 - Math.pow(1 - progress, 3)
      setValue(Math.round(eased * target))

      if (progress < 1) {
        rafId.current = requestAnimationFrame(animate)
      }
    }

    rafId.current = requestAnimationFrame(animate)
    return () => { if (rafId.current) cancelAnimationFrame(rafId.current) }
  }, [target, duration])

  return value
}
