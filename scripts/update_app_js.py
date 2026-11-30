with open('web/app.js', 'r', encoding='utf-8') as f:
    content = f.read()

target = """      const defaultSvg1 = '<svg viewBox="0 0 270 180" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><circle cx="236" cy="24" r="19"/><path d="M 270 39 C 248 42 227 55 227 73 C 227 86 230 94 236 100 L 270 80 Z"/></svg>';
      const defaultSvg2 = '<svg viewBox="0 0 270 180" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 230 0 L 221 35 C 219 44 219 50 219 56 L 231 74 L 253 60 C 255 45 257 40 266 5 L 269 0 Z"/><path d="M 234 82 C 231 84 231 88 235 89 L 270 69 L 269 61 Z"/></svg>';
      const defaultSvg3 = '<svg viewBox="0 0 270 180" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 215 -14 Q 220 0 234 5 Q 220 10 215 24 Q 210 10 196 5 Q 210 0 215 -14 Z"/><path d="M 268 -24 Q 276 4 300 12 Q 276 20 268 48 Q 260 20 236 12 Q 260 4 268 -24 Z"/></svg>';"""

replacement = """      const defaultSvg1 = '<svg viewBox="0 0 270 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><circle cx="236" cy="30" r="22"/><path d="M 270 48 C 244 52 222 68 222 90 C 222 106 226 116 234 122 L 270 98 Z"/></svg>';
      const defaultSvg2 = '<svg viewBox="0 0 270 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 230 0 L 219 42 C 217 53 217 60 217 67 L 231 88 L 257 72 C 259 54 261 48 270 6 L 270 0 Z"/><path d="M 235 98 C 231 100 231 105 236 106 L 270 82 L 270 73 Z"/></svg>';
      const defaultSvg3 = '<svg viewBox="0 0 270 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 215 -10 Q 221 6 238 12 Q 221 18 215 34 Q 209 18 192 12 Q 209 6 215 -10 Z"/><path d="M 268 -20 Q 277 12 305 21 Q 277 30 268 62 Q 259 30 231 21 Q 259 12 268 -20 Z"/></svg>';"""

norm = content.replace('\r\n', '\n')
if target in norm:
    norm = norm.replace(target, replacement)
    with open('web/app.js', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(norm.replace('\n', '\r\n'))
    print('Updated web/app.js!')
else:
    print('Target not found in app.js!')
