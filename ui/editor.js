export default function render({parentElement, data, setStateValue}) {
  const find = selector => parentElement.querySelector(selector);
  const canvas = find("canvas"), context = canvas.getContext("2d");
  const slider = find("input"), output = find("output"), reset = find("button");
  const {width, height, maxZoom} = data;
  let {zoom, pan_x: x, pan_y: y} = data.frame;
  let drag = null;
  const clamp = v => Math.max(0, Math.min(1, v));
  const image = new Image();
  slider.max = maxZoom;
  canvas.style.width = `min(100%, ${Math.round(445 * width / height)}px)`;

  // Calculate the window in oriented original pixels, including rounding at the edges.
  function paint() {
    const w = Math.max(1, Math.round(width / zoom));
    const h = Math.max(1, Math.round(height / zoom));
    const left = Math.round((width - w) * x);
    const top = Math.round((height - h) * y);
    if (image.naturalWidth) {
      const sx = image.naturalWidth / width, sy = image.naturalHeight / height;
      context.drawImage(image, left*sx, top*sy, w*sx, h*sy, 0, 0, canvas.width, canvas.height);
    }
    slider.value = zoom;
    output.value = zoom.toFixed(1) + "×";
    reset.disabled = zoom === 1;
    canvas.classList.toggle("movable", zoom > 1);
    find("p").textContent = zoom === 1
      ? "Full photo · Zoom in to adjust the area."
      : "Drag the photo or use the arrow keys to adjust the area.";
  }
  function commit() {
    setStateValue("frame", {zoom, pan_x:x, pan_y:y});
  }
  image.onload = () => {
    canvas.width = image.naturalWidth;
    canvas.height = image.naturalHeight;
    paint();
  };
  image.src = data.src;
  slider.oninput = () => {
    zoom = Number(slider.value);
    if (zoom === 1) x = y = 0.5;
    paint();
  };
  slider.onchange = commit;
  reset.onclick = () => {
    zoom = 1;
    x = y = 0.5;
    paint();
    commit();
  };
  canvas.onpointerdown = e => {
    if (zoom === 1 || !e.isPrimary || e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    drag = {id:e.pointerId, left:e.clientX, top:e.clientY, x, y};
    canvas.focus({preventScroll:true});
  };
  canvas.onpointermove = e => {
    if (e.pointerId !== drag?.id) return;
    const rect = canvas.getBoundingClientRect();
    x = clamp(drag.x - (e.clientX - drag.left) / (rect.width * (zoom - 1)));
    y = clamp(drag.y - (e.clientY - drag.top) / (rect.height * (zoom - 1)));
    paint();
  };
  canvas.onlostpointercapture = e => {
    if (e.pointerId !== drag?.id) return;
    drag = null;
    commit();
  };
  canvas.onkeydown = e => {
    if (zoom === 1) return;
    const moves = {ArrowLeft:[-1,0], ArrowRight:[1,0], ArrowUp:[0,-1], ArrowDown:[0,1]};
    const move = moves[e.key];
    if (!move) return;
    e.preventDefault();
    x = clamp(x + move[0] * 0.05);
    y = clamp(y + move[1] * 0.05);
    paint();
    commit();
  };
  return () => { image.onload = null; };
}
