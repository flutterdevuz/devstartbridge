import os

# 1. Update web/index.html
index_path = os.path.join('web', 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

# Make sure #onboard-fullscreen-header is always displayed (no style="display:none;")
html = html.replace('id="onboard-fullscreen-header" class="onboard-fullscreen-header" style="display:none;"', 'id="onboard-fullscreen-header" class="onboard-fullscreen-header"')

# Remove the old close button since header has the exit button
html = html.replace('<button class="auth-modal-close" onclick="closeAuthModal()">&times;</button>', '')

# Wrap .auth-modal-left and .auth-modal-right in .auth-modal-body-wrapper and .auth-modal-content-box
wrapper_start = '''
      <!-- FULLSCREEN BODY WRAPPER -->
      <div class="auth-modal-body-wrapper">
        <div class="auth-modal-content-box">
'''
wrapper_end = '''
        </div>
      </div>
'''

if 'auth-modal-body-wrapper' not in html:
    # Find start of auth-modal-left
    left_marker = '<!-- LEFT COLUMN (MULTI-STEP FLOW) -->'
    idx_left = html.find(left_marker)
    if idx_left != -1:
        html = html[:idx_left] + wrapper_start + '\n' + html[idx_left:]
    
    # Find end of auth-modal-right
    right_end_marker = '<!-- RIGHT COLUMN (3D GLASS SCULPTURE EXACT FIGMA ASSET) -->'
    idx_right = html.find(right_end_marker)
    if idx_right != -1:
        # find the closing </div> of auth-modal-right
        close_div = html.find('</div>', html.find('class="auth-3d-img"', idx_right)) + 6
        html = html[:close_div] + '\n' + wrapper_end + html[close_div:]

# Update version
html = html.replace('src="app.js?v=3.5"', 'src="app.js?v=4.0"')
html = html.replace('src="app.js?v=3.2"', 'src="app.js?v=4.0"')
html = html.replace('src="app.js?v=3.0"', 'src="app.js?v=4.0"')

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)
print('index.html updated successfully!')
