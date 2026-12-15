$("work").innerHTML =
  `<div class="stack"><div class="row" id="seeds"></div><div class="stack live panel"><div class="row"><input id="text" aria-label="Mô tả ảnh" placeholder="a city street" maxlength="1000"><button id="go" class="primary">Tìm trong chỉ mục local</button><button id="gallery">Thư viện</button></div><details><summary>Thêm ảnh vào chỉ mục local</summary><div class="row"><input type="file" id="file" aria-label="Ảnh mới" accept="image/*"><button id="add">Lưu ảnh và vector</button></div></details></div><div id="caption"></div><div id="out"></div></div><dialog id="zoom"><button id="close">Đóng ×</button><img id="large" alt=""></dialog>`;
function show(items, label) {
  $("caption").textContent = label;
  const out = $("out");
  out.replaceChildren();
  if (!items.length)
    out.textContent = "Chưa có ảnh. Thêm ảnh vào chỉ mục để bắt đầu.";
  for (const [index, item] of items.entries()) {
    const card = button("", () => {
        $("large").src = item.url;
        $("large").alt = item.name;
        $("zoom").showModal();
      }),
      photo = node("img"),
      title = node("div", null, "between");
    photo.src = item.url;
    photo.alt = item.name;
    title.append(
      node("b", String(index + 1).padStart(2, "0") + " / " + item.name),
    );
    if (item.score != null)
      title.append(node("span", item.score.toFixed(3), "pill"));
    card.append(photo, title);
    out.append(card);
  }
}
$("close").onclick = () => $("zoom").close();
presets(
  "seeds",
  examples.map((x) => x.query),
  (i) => {
    $("text").value = examples[i].query;
    show(examples[i].items, "6 tranh mẫu · xếp theo độ tương đồng cosine");
  },
);
$("go").onclick = () =>
  run(async () => {
    const text = $("text").value.trim();
    if (!text) throw Error("Nhập mô tả ảnh.");
    const r = await api("search", { text, limit: 12 });
    clearPreset("seeds");
    show(r.items, "Chỉ mục local · " + text);
  });
async function gallery() {
  const items = await api("gallery");
  clearPreset("seeds");
  show(items, "Thư viện local · tối đa 100 ảnh mới nhất");
}
$("gallery").onclick = () => run(gallery);
$("add").onclick = () =>
  run(async () => {
    await api("index", upload());
    await gallery();
  });
