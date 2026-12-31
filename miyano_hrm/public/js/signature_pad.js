// Copyright (c) 2026, Miyano Việt Nam.
// Khung ký bằng ngón tay, dùng chung cho kho chữ ký trong Desk và trang /my-signature.

(() => {
	const INK = "#14286e";
	const WIDTH = 3;
	const EXPORT_WIDTH = 1200;
	const EXPORT_HEIGHT = 900;
	// chừa cho nửa bề rộng nét, để nét sát mép không bị cắt
	const EDGE = 2;
	const STYLE = `
.mvl-sign { position: relative; height: min(46vh, 260px); min-height: 170px; border: 2px dashed #a6b1b9; border-radius: 10px; background: #fff; overflow: hidden; }
.mvl-sign canvas { position: absolute; inset: 0; width: 100%; height: 100%; touch-action: none; -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; cursor: crosshair; }
.mvl-sign-line { position: absolute; left: 8%; right: 8%; bottom: 24%; border-bottom: 1px solid #dfe3e8; pointer-events: none; }
.mvl-sign-hint { position: absolute; inset: 0; display: grid; place-items: center; color: #6b7682; pointer-events: none; }
.mvl-sign-warning { position: absolute; top: 0; left: 0; right: 0; padding: 6px 10px; background: #fdecec; color: #b52a2a; font-size: 14px; font-weight: 600; pointer-events: none; }
.mvl-sign.outside { border-color: #d64545; }
@media (orientation: landscape) and (max-height: 480px) { .mvl-sign { height: 58vh; } }`;

	class SignaturePad {
		constructor(parent, { hint, warning, onchange }) {
			if (!document.getElementById("mvl-sign-style")) {
				const style = document.createElement("style");
				style.id = "mvl-sign-style";
				style.textContent = STYLE;
				document.head.append(style);
			}
			this.onchange = onchange;
			// nét lưu theo khung lúc bắt đầu vẽ, nên xoay máy không mất nét
			this.strokes = [];
			this.base = null;
			this.pointer = null;
			this.locked = false;

			const box = document.createElement("div");
			box.className = "mvl-sign";
			box.innerHTML = '<div class="mvl-sign-line"></div><div class="mvl-sign-hint"></div><canvas></canvas><div class="mvl-sign-warning" role="alert"></div>';
			this.hint = box.querySelector(".mvl-sign-hint");
			this.hint.textContent = hint;
			this.box = box;
			this.warning = box.querySelector(".mvl-sign-warning");
			this.warning.textContent = warning;
			this.canvas = box.querySelector("canvas");
			this.canvas.setAttribute("aria-label", hint);
			this.ctx = this.canvas.getContext("2d");
			parent.append(box);
			this.listen();
			new ResizeObserver(() => this.draw()).observe(this.canvas);
			this.draw();
		}

		get empty() {
			return !this.strokes.length;
		}

		// có nét chạy ra ngoài khung: chữ ký bị cụt, không được lưu
		get outside() {
			return this.strokes.some((stroke) => stroke.outside);
		}

		get ready() {
			return !this.locked && !this.empty && !this.outside;
		}

		listen() {
			const { canvas } = this;
			canvas.addEventListener("pointerdown", (event) => {
				// một ngón: chạm thêm ngón khác hay lòng bàn tay thì bỏ qua
				if (this.locked || this.pointer !== null || event.button > 0) return;
				event.preventDefault();
				if (this.empty) this.base = { w: canvas.clientWidth, h: canvas.clientHeight };
				this.pointer = event.pointerId;
				canvas.setPointerCapture(this.pointer);
				this.strokes.push([this.point(event)]);
				this.draw();
			});
			canvas.addEventListener("pointermove", (event) => {
				if (event.pointerId !== this.pointer) return;
				const events = event.getCoalescedEvents ? event.getCoalescedEvents() : [];
				const stroke = this.strokes[this.strokes.length - 1];
				for (const e of events.length ? events : [event]) {
					if (!this.contains(e)) {
						stroke.outside = true;
						this.pointer = null;
						break;
					}
					stroke.push(this.point(e));
				}
				this.draw();
			});
			const lift = (event) => {
				if (event.pointerId === this.pointer) this.pointer = null;
			};
			canvas.addEventListener("pointerup", lift);
			canvas.addEventListener("pointercancel", lift);
		}

		view() {
			const { base } = this;
			const w = this.canvas.clientWidth;
			const h = this.canvas.clientHeight;
			const scale = base ? Math.min(w / base.w, h / base.h) : 1;
			return {
				w,
				h,
				scale,
				dx: base ? (w - base.w * scale) / 2 : 0,
				dy: base ? (h - base.h * scale) / 2 : 0,
			};
		}

		contains(event) {
			const box = this.canvas.getBoundingClientRect();
			return (
				event.clientX >= box.left + EDGE &&
				event.clientX <= box.right - EDGE &&
				event.clientY >= box.top + EDGE &&
				event.clientY <= box.bottom - EDGE
			);
		}

		point(event) {
			const box = this.canvas.getBoundingClientRect();
			const v = this.view();
			return [
				(event.clientX - box.left - v.dx) / v.scale,
				(event.clientY - box.top - v.dy) / v.scale,
			];
		}

		draw() {
			const { canvas, ctx } = this;
			const ratio = window.devicePixelRatio || 1;
			const v = this.view();
			const w = Math.round(v.w * ratio);
			const h = Math.round(v.h * ratio);
			if (canvas.width !== w || canvas.height !== h) {
				canvas.width = w;
				canvas.height = h;
			}
			ctx.setTransform(1, 0, 0, 1, 0, 0);
			ctx.clearRect(0, 0, w, h);
			ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
			this.paint(ctx, v.scale, v.dx, v.dy);
			this.hint.style.display = this.empty ? "" : "none";
			this.warning.style.display = this.outside ? "" : "none";
			this.box.classList.toggle("outside", this.outside);
			this.onchange && this.onchange(this);
		}

		paint(target, scale, dx, dy) {
			target.strokeStyle = target.fillStyle = INK;
			target.lineCap = target.lineJoin = "round";
			target.lineWidth = WIDTH * scale;
			const at = (p) => [p[0] * scale + dx, p[1] * scale + dy];
			for (const points of this.strokes) {
				if (points.length < 3) {
					target.beginPath();
					target.arc(...at(points[0]), (WIDTH * scale) / 2, 0, Math.PI * 2);
					target.fill();
				}
				if (points.length < 2) continue;
				target.beginPath();
				target.moveTo(...at(points[0]));
				for (let i = 1; i < points.length - 1; i++) {
					const [x, y] = at(points[i]);
					const [nx, ny] = at(points[i + 1]);
					target.quadraticCurveTo(x, y, (x + nx) / 2, (y + ny) / 2);
				}
				target.lineTo(...at(points[points.length - 1]));
				target.stroke();
			}
		}

		undo() {
			this.strokes.pop();
			this.draw();
		}

		clear() {
			this.strokes = [];
			this.pointer = null;
			this.draw();
		}

		lock(locked) {
			this.locked = locked;
			this.draw();
		}

		// PNG nền trong
		image() {
			// lấy theo nét vẽ, không theo khung: xoay máy giữa chừng thì nét sau nằm ngoài khung lúc đầu
			const points = this.strokes.flat();
			const xs = points.map((p) => p[0]);
			const ys = points.map((p) => p[1]);
			const left = Math.min(...xs) - WIDTH * 2;
			const top = Math.min(...ys) - WIDTH * 2;
			const w = Math.max(...xs) + WIDTH * 2 - left;
			const h = Math.max(...ys) + WIDTH * 2 - top;
			const scale = Math.min(EXPORT_WIDTH / w, EXPORT_HEIGHT / h, 4);
			const sheet = document.createElement("canvas");
			sheet.width = Math.ceil(w * scale);
			sheet.height = Math.ceil(h * scale);
			this.paint(sheet.getContext("2d"), scale, -left * scale, -top * scale);
			return sheet.toDataURL("image/png");
		}
	}

	window.MiyanoSignaturePad = SignaturePad;
})();
