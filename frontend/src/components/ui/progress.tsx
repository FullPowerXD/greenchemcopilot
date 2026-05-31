import * as React from "react"
import { cn } from "@/lib/utils"

type ProgressProps = React.HTMLAttributes<HTMLDivElement> & {
  value?: number
  max?: number
  indicatorClassName?: string
}

function Progress({ className, value = 0, max = 100, indicatorClassName, ...props }: ProgressProps) {
  const pct = Math.min(Math.max((value / max) * 100, 0), 100)
  return (
    <div className={cn("relative h-4 w-full overflow-hidden rounded-full bg-gray-100", className)} {...props}>
      <div
        className={cn("h-full w-full flex-1 bg-green-600 transition-all", indicatorClassName)}
        style={{ width: `${pct}%` }}
      />
    </div>
  )
}

export { Progress }
