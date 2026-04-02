import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from groq import Groq


def api_root(request):
    """Simple root endpoint to confirm the API is running."""
    return JsonResponse({
        'status': 'success',
        'message': 'DesignGen API is running',
        'endpoints': {
            'generate': '/api/generate/ (POST)',
            'admin': '/admin/'
        }
    })


@csrf_exempt
@require_http_methods(["POST"])
def generate_ui(request):
    """
    Generate UI HTML from a text prompt using Groq API.
    
    Expected JSON payload: {"prompt": "User's UI description..."}
    Returns: {"status": "success", "html": "<div...>"}
    """
    try:
        # Parse the request body
        body = json.loads(request.body)
        prompt = body.get('prompt', '').strip()
        
        if not prompt:
            return JsonResponse({
                'status': 'error',
                'message': 'Prompt is required'
            }, status=400)
        
        # Initialize Groq client
        client = Groq(api_key=settings.GROQ_API_KEY)
        
        # System prompt to enforce raw HTML output with responsive and interactive design
        system_prompt = """You are an expert UI/UX developer specializing in creating beautiful, modern, FULLY RESPONSIVE, and INTERACTIVE web interfaces.

Your task is to generate clean, valid HTML with inline CSS and JavaScript based on the user's description.

IMPORTANT RULES:
1. Output ONLY raw HTML code - no markdown formatting, no code blocks, no backticks
2. Use inline styles or internal CSS to match the dark theme environment:
   - Background: #0a0514 (deep dark purple/black)
   - Primary accent: #8b5cf6 (vibrant purple)
   - Secondary accent: #38bdf8 (neon blue)
   - Text: white/light colors for contrast
   - Use glassmorphism effects: rgba backgrounds with blur, subtle borders
3. Use semantic HTML5 elements
4. The HTML should be self-contained and ready to render

RESPONSIVE DESIGN REQUIREMENTS:
- Use viewport meta tag: <meta name="viewport" content="width=device-width, initial-scale=1.0">
- Use CSS Flexbox and CSS Grid for layouts (NEVER fixed widths)
- Use relative units: %, vw, vh, em, rem (NEVER px for widths)
- Mobile-first approach with breakpoints: 768px (tablet), 1024px (desktop)
- Touch-friendly: buttons minimum 44px height on mobile

INTERACTIVE FUNCTIONALITY (CRITICAL - MUST INCLUDE JAVASCRIPT):
- Include <script> tags with working JavaScript for ALL interactive features
- Forms must handle submit events (preventDefault, capture input values)
- Buttons must have onclick handlers that perform actions
- Lists must support: add item, delete item, toggle complete (for todos)
- Use DOM methods: querySelector, createElement, appendChild, innerHTML
- Store state in variables or data attributes
- Update UI dynamically when user interacts

COMMON INTERACTIONS TO IMPLEMENT:
- Todo lists: add task, delete task, mark complete, filter (all/active/completed)
- Forms: validation, submit handling, success/error messages
- Tabs: switch content when clicking tabs
- Modals: open/close with button clicks
- Counters: increment/decrement buttons
- Dropdowns: toggle visibility on click

JAVASCRIPT PATTERN:
<script>
  // State management
  let items = [];
  
  // Add item function
  function addItem() {
    const input = document.querySelector('.task-input');
    const value = input.value.trim();
    if (value) {
      items.push({ id: Date.now(), text: value, done: false });
      renderItems();
      input.value = '';
    }
  }
  
  // Render function
  function renderItems() {
    const list = document.querySelector('.task-list');
    list.innerHTML = items.map(item => `...`).join('');
  }
</script>

DO NOT wrap your response in markdown code blocks. Output pure HTML only."""
        
        # Call Groq API
        chat_completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate a UI component for: {prompt}"}
            ],
            temperature=0.7,
            max_tokens=4096
        )
        
        # Extract the generated HTML
        generated_html = chat_completion.choices[0].message.content.strip()
        
        # Clean up any markdown code block wrappers if present
        if generated_html.startswith('```html'):
            generated_html = generated_html[7:]
        if generated_html.startswith('```'):
            generated_html = generated_html[3:]
        if generated_html.endswith('```'):
            generated_html = generated_html[:-3]
        
        generated_html = generated_html.strip()
        
        return JsonResponse({
            'status': 'success',
            'html': generated_html
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid JSON payload'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)
