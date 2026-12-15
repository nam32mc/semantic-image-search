const $ = (id) => document.getElementById(id),
  online = location.pathname === "/" && location.protocol.startsWith("http");
if (online) {
  document.body.classList.add("online");
  $("hint").textContent =
    "Chọn ví dụ để xem lại kết quả đã lưu hoặc nhập dữ liệu mới để gọi API trên máy.";
}
function mode(text = "Mẫu có sẵn") {
  $("mode").textContent = text;
  $("status").textContent = "";
}
function node(tag, text, cls) {
  const n = document.createElement(tag);
  if (text != null) n.textContent = text;
  if (cls) n.className = cls;
  return n;
}
function button(text, action, cls) {
  const n = node("button", text, cls);
  n.onclick = action;
  return n;
}
function presets(id, names, action) {
  const box = $(id);
  box.replaceChildren(
    ...names.map((s, i) =>
      button(s, () => {
        mode();
        for (const [j, b] of [...box.children].entries())
          b.setAttribute("aria-pressed", i === j);
        action(i);
      }),
    ),
  );
  box.firstChild.click();
}
function clearPreset(id) {
  for (const n of $(id).children) n.removeAttribute("aria-pressed");
}
function table(cols, rows) {
  const t = node("table"),
    wrap = node("div", null, "scroll");
  for (const [i, row] of [cols, ...rows].entries()) {
    const tr = node("tr");
    for (const value of row) tr.append(node(i ? "td" : "th", value ?? "—"));
    t.append(tr);
  }
  wrap.append(t);
  return wrap;
}
function bar(name, value, label) {
  const box = node("div"),
    title = node("div", null, "between"),
    track = node("div", null, "bar"),
    line = node("i");
  title.append(
    node("span", name),
    node("b", label ?? (value * 100).toFixed(1) + "%"),
  );
  line.style.width = Math.min(100, Math.max(value * 100, 0)) + "%";
  track.append(line);
  box.append(title, track);
  return box;
}
async function api(path, body) {
  const file = body instanceof FormData;
  const r = await fetch(
    "/api/" + path,
    body === undefined
      ? {}
      : {
          method: "POST",
          headers: file ? {} : { "Content-Type": "application/json" },
          body: file ? body : JSON.stringify(body),
        },
  );
  if (!r.ok) {
    const data = await r.json().catch(() => ({}));
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Không xử lý được dữ liệu. Kiểm tra đầu vào và môi trường chạy model.",
    );
  }
  return r.json();
}
function upload() {
  const file = $("file").files[0];
  if (!file) throw Error("Chọn tệp trước khi xử lý.");
  const form = new FormData();
  form.append("file", file);
  return form;
}
async function run(task) {
  const status = $("status");
  status.className = "";
  status.textContent =
    "Đang xử lý trên máy… Lần đầu tải mô hình có thể mất vài phút.";
  $("work").inert = true;
  try {
    await task();
    mode("Kết quả API");
  } catch (e) {
    status.className = "error";
    status.textContent = e.message;
  } finally {
    $("work").inert = false;
  }
}
function download(name, data) {
  const csv = name.endsWith(".csv");
  const body = csv
    ? "\ufeff" +
      data
        .map((row) =>
          row
            .map(
              (x) =>
                '"' +
                String(x ?? "")
                  .replace(/^(?=\s*[=+@-])/, "'")
                  .replaceAll('"', '""') +
                '"',
            )
            .join(","),
        )
        .join("\r\n")
    : JSON.stringify(data, null, 2);
  const a = node("a");
  a.href = URL.createObjectURL(
    new Blob([body], {
      type: csv ? "text/csv;charset=utf-8" : "application/json",
    }),
  );
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
