import gradio as gr


def about_section():
    carousel_html = r"""
    <!-- CSS-only carousel: no JS needed (good for Gradio) -->
    <div class="carousel-wrap">
      <input type="radio" name="c" id="c1" checked>
      <input type="radio" name="c" id="c2">
      <input type="radio" name="c" id="c3">

      <div class="carousel">
        <div class="slides">
          <figure class="slide s1"><img src="https://i.postimg.cc/44tgy2FN/extractt.jpg" alt="slide1"></figure>
          <figure class="slide s2"><img src="https://i.postimg.cc/5NL2c2Mg/summary.jpg" alt="slide2"></figure>
          <figure class="slide s3"><img src="https://i.postimg.cc/5y5T3GZB/explain.jpg" alt="slide3"></figure>
        </div>

        <!-- prev buttons -->
        <label for="c3" class="nav prev prev1" aria-label="Previous slide">‹</label>
        <label for="c1" class="nav prev prev2" aria-label="Previous slide">‹</label>
        <label for="c2" class="nav prev prev3" aria-label="Previous slide">‹</label>

        <!-- next buttons -->
        <label for="c2" class="nav next next1" aria-label="Next slide">›</label>
        <label for="c3" class="nav next next2" aria-label="Next slide">›</label>
        <label for="c1" class="nav next next3" aria-label="Next slide">›</label>

        <!-- pager dots -->
        <div class="dots">
          <label for="c1" class="dot" aria-label="Go to slide 1"></label>
          <label for="c2" class="dot" aria-label="Go to slide 2"></label>
          <label for="c3" class="dot" aria-label="Go to slide 3"></label>
        </div>
      </div>
    </div>

    <div class="carousel-text" style="text-align:center; max-width:800px; margin:20px auto;">
      <h2 style="font-weight:bold; font-size:28px; margin-bottom:12px;">AI Academic Assistant
Makes Studying Easier</h2>
      <p style="font-size:16px; line-height:1.5; color:#333;">
        Transform your study sessions by uploading your documents to AI Academic Assistant, which will automatically highlight important topics, summarize key points, and provide clear explanations in seconds.
      </p>
    </div>

    <style>
    .carousel-wrap { display:flex; justify-content:center; padding:18px 0; }
    .carousel { position:relative; width:min(95vw,900px); border-radius:12px; overflow:hidden; box-shadow:0 8px 30px rgba(10,15,25,0.12); }
    .slides { position:relative; height:420px; background:#000; }
    .slide { position:absolute; inset:0; opacity:0; transition: opacity .36s ease; display:grid; place-items:center; }
    .slide img { width:100%; height:100%; object-fit:cover; display:block; }
    #c1:checked ~ .carousel .slides .s1 { opacity:1; z-index:2; }
    #c2:checked ~ .carousel .slides .s2 { opacity:1; z-index:2; }
    #c3:checked ~ .carousel .slides .s3 { opacity:1; z-index:2; }
    .carousel-wrap input[type="radio"]{ display:none; }
    .nav { position:absolute; top:50%; transform:translateY(-50%); width:44px; height:44px; border-radius:50%; background:rgba(0,0,0,0.5); color:white; font-size:26px; line-height:1; display:none; align-items:center; justify-content:center; cursor:pointer; user-select:none; box-shadow:0 6px 14px rgba(0,0,0,0.25); transition: transform .12s ease, background .12s ease; }
    .nav:hover { transform: translateY(-50%) scale(1.04); background: rgba(0,0,0,0.75); }
    .prev { left:14px; }
    .next { right:14px; }
    #c1:checked ~ .carousel .prev.prev1,
    #c1:checked ~ .carousel .next.next1,
    #c2:checked ~ .carousel .prev.prev2,
    #c2:checked ~ .carousel .next.next2,
    #c3:checked ~ .carousel .prev.prev3,
    #c3:checked ~ .carousel .next.next3 { display:flex; }
    .dots { position:absolute; left:50%; transform:translateX(-50%); bottom:12px; display:flex; gap:8px; z-index:10; }
    .dot { width:10px; height:10px; border-radius:50%; background:rgba(255,255,255,0.45); cursor:pointer; }
    #c1:checked ~ .carousel .dots label[for="c1"],
    #c2:checked ~ .carousel .dots label[for="c2"],
    #c3:checked ~ .carousel .dots label[for="c3"] { background:white; transform:scale(1.15); }
    @media (max-width:600px){ .slides { height:260px; } .nav { width:38px; height:38px; font-size:22px; } }
    #start-btn { background:none !important; border:none !important; color:#333; font-weight:bold; font-size:18px; padding:10px 24px; cursor:pointer; }
    #start-btn:hover { color:#ff4c4c; transform:scale(1.1); }
    </style>
    """

    with gr.Blocks() as comp:
        gr.HTML(carousel_html)

    return comp
