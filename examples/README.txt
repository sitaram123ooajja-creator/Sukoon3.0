visual-timing.json  — full example (JSON). Keys:
  file (name or relative path)  start/end/duration (seconds; or "mm:ss.ms")  enabled  target[motionGraphics|keyframes]
  fit: contain | cover | stretch   effects{enabled,preset,entrance,exit,intensity,speed,effectDuration,entranceDuration,exitDuration}
  keyframes[{time (relative to the visual's start), x,y (0..1, 0.5 = centre), scale, rotation(deg), opacity(0..1), blur(px), ease}]
  Top level: version, timebase = seconds | milliseconds | frames (+ "fps"), keyframeTime = relative | absolute
  Entry with "duration" and no "start" is placed right after the previous entry (sequential mode).
Presets: slow-zoom zoom-in zoom-out gentle-pan left-to-right right-to-left fade-in fade-out cross-dissolve parallax float emotional ken-burns
Entrance: fade crossfade slide-up slide-left zoom none   Exit: fade slide-down zoom none
visual-timing.csv — same in spreadsheet form (columns: file,start,end,duration,enabled,target,fit,effect,entrance,exit,intensity,speed; target separated by |).
Put the file in the root of the folder you pick. Duplicate file names in different sub-folders: write the path ("photos/a.png").
