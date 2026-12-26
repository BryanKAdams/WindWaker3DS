const token = new URLSearchParams(location.search).get("t") || "";
const $ = (id) => document.getElementById(id);
let iso = "", where = "card", card = "", wifi = "", working = false, cardsShown = "";

async function call(path, body = {}) {
  const answer = await fetch("/" + path, {
    method: "POST", cache: "no-store", headers: { "Content-Type": "application/json", "X-Setup": token }, body: JSON.stringify(body),
  });
  return answer.json();
}

// Text is never read as HTML: file names and drive names come from outside.
function status(box, ok, title, detail) {
  box.className = "status-box " + (ok ? "ok" : "err");
  const strong = document.createElement("strong");
  strong.textContent = title;
  box.replaceChildren(strong);
  if (detail) box.append(document.createElement("br"), detail);
}

function refresh() {
  const place = where === "folder" || (where === "card" ? card : wifi);
  $("num-1").classList.toggle("step-ok", !!iso);
  $("num-2").classList.toggle("step-ok", !!place);
  $("start").disabled = working || !iso || !place;
  $("pick").disabled = working;
  $("pick").textContent = iso ? "Choose another" : "Choose file";
  document.querySelectorAll(".choice, .sd-chip, #address, #test-wifi").forEach((x) => { x.disabled = working; });
  $("hint").textContent = working ? "Leave this window open. You can use your PC for other things."
    : !iso ? "First choose your disc image."
    : !place ? (where === "card" ? "Now put your 3DS's SD card in this PC." : "Now connect to your 3DS.")
    : "Everything is ready. If it gets interrupted, just start it again.";
}

function useDisc(disc) {
  iso = disc.ok ? disc.path : "";
  status($("iso-status"), disc.ok, disc.title, disc.detail);
  refresh();
}

function choose(place) {
  where = place;
  document.querySelectorAll(".choice").forEach((x) => {
    x.classList.toggle("selected", x.dataset.where === place);
    x.setAttribute("aria-checked", x.dataset.where === place);
  });
  document.querySelectorAll(".where").forEach((x) => x.classList.toggle("hidden", x.dataset.for !== place));
  refresh();
}

function showCards(cards) {
  const now = JSON.stringify(cards) + working;
  if (now === cardsShown) return;
  cardsShown = now;
  const usable = cards.filter((c) => c.enough).map((c) => c.path);
  if (!usable.includes(card)) card = usable.length === 1 ? usable[0] : "";
  const box = $("cards");
  if (!cards.length) {
    const text = document.createElement("p");
    text.className = "muted waiting";
    text.textContent = "Waiting for your card. Turn the 3DS off, take its SD card out and put it in this PC. It shows up here by itself.";
    box.replaceChildren(text);
  } else {
    box.replaceChildren(...cards.map((c) => {
      const chip = document.createElement("button"), name = document.createElement("strong"), info = document.createElement("small");
      chip.className = "sd-chip" + (c.path === card ? " selected" : "");
      name.textContent = `3DS SD card (${c.path})`;
      info.textContent = `${(c.free / 1e9).toFixed(1)} GB free` + (c.enough ? "" : ". The game needs about 2.8 GB: free some space first") +
        (c.has_game ? ". Wind Waker is already on it: only what changed is copied" : "");
      chip.append(name, info);
      chip.disabled = working || !c.enough;
      chip.onclick = () => { card = c.path; cardsShown = ""; showCards(cards); };
      return chip;
    }));
  }
  refresh();
}

async function connect() {
  const address = $("address").value.trim();
  wifi = "";
  refresh();
  $("test-wifi").disabled = true;
  status($("wifi-status"), true, "Connecting...");
  const answer = await call("wifi", { address });
  if (answer.problem) status($("wifi-status"), false, "Not connected", answer.problem);
  else { wifi = address; status($("wifi-status"), true, "Connected to your 3DS"); }
  refresh();
}

function finished(state) {
  working = false;
  $("progress").classList.toggle("hidden", !state.ok);
  if (!state.ok) {
    status($("problem"), false, "Setup stopped", state.problem);
    cardsShown = "";
    refresh();
    return;
  }
  $("done-first").textContent = state.where === "card" ? "Eject the card in Windows, put it back in your 3DS and turn it on."
    : state.where === "wifi" ? "Close ftpd on the 3DS."
    : "Copy everything inside the folder to the top level of your 3DS's SD card, then put the card back in the 3DS.";
  $("cia").textContent = state.cia;
  $("plain").classList.toggle("hidden", state.cia === "WindWaker3DS.cia");
  $("open-folder").classList.toggle("hidden", state.where !== "folder");
  $("steps").classList.add("hidden");
  $("done").classList.remove("hidden");
  if (state.where === "folder") call("open-folder");
}

async function tick() {
  try {
    if (working) {
      const state = await call("status");
      $("stage").textContent = state.stage;
      $("percent").textContent = state.percent + "%";
      $("fill").style.width = state.percent + "%";
      $("log").textContent = state.log.join("\n");
      if (state.notice) status($("notice"), false, "Something on this PC is holding Setup back", state.notice);
      $("notice").classList.toggle("hidden", !state.notice);
      if (state.done) finished(state);
    } else if ($("done").classList.contains("hidden")) {
      showCards(await call("cards"));
    } else {
      await call("status");
    }
  } catch (error) {
    if (working) status($("problem"), false, "Setup was closed", "Start WindWaker3DS-Setup.exe again. It continues where it stopped.");
  }
  setTimeout(tick, working ? 500 : 2000);
}

$("pick").onclick = async () => {
  const disc = await call("pick");
  if (disc) useDisc(disc);
};
document.querySelectorAll(".choice").forEach((x) => { x.onclick = () => choose(x.dataset.where); });
$("test-wifi").onclick = connect;
$("address").onkeydown = (e) => { if (e.key === "Enter") connect(); };
$("address").oninput = () => { wifi = ""; refresh(); };
$("open-folder").onclick = () => call("open-folder");
$("again").onclick = () => { $("done").classList.add("hidden"); $("steps").classList.remove("hidden"); $("progress").classList.add("hidden"); cardsShown = ""; refresh(); };
$("start").onclick = async () => {
  working = true;
  refresh();
  $("problem").classList.add("hidden");
  const answer = await call("start", { iso, where, target: where === "card" ? card : wifi });
  if (!answer.ok) return finished({ ok: false, problem: answer.problem });
  $("stage").textContent = "Starting";
  $("fill").style.width = "0%";
  $("progress").classList.remove("hidden");
  $("details").classList.remove("hidden");
};
addEventListener("beforeunload", (e) => { if (working) e.preventDefault(); });
addEventListener("pagehide", () => navigator.sendBeacon("/closing?t=" + token, "{}"));

choose("card");
call("status").then((state) => {  // the page was opened again in the middle of the work
  if (!state.running) return;
  working = true;
  where = state.where;
  $("progress").classList.remove("hidden");
  $("details").classList.remove("hidden");
  refresh();
});
call("discs").then((discs) => { if (!iso && discs.length) useDisc({ ...discs[0], title: "Found your disc image" }); });
tick();
