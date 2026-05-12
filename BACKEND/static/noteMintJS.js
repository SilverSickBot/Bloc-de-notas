const addBox     = document.querySelector(".add-box"),
      popupBox   = document.querySelector(".popup-box"),
      popupTitle = popupBox.querySelector("header p"),
      closeIcon  = popupBox.querySelector("header i"),
      titleTag   = popupBox.querySelector("input"),
      descTag    = popupBox.querySelector("textarea"),
      addBtn     = popupBox.querySelector("button");

const months = ["Enero","Febrero","Marzo","Abril","Mayo","Junio",
                "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"];

let isUpdate = false, updateId;

// ── Abrir popup nueva nota ────────────────────────────────────────────────────
addBox.addEventListener("click", () => {
    popupTitle.innerText = "Agregar nueva nota";
    addBtn.innerText     = "Guardar nota";
    popupBox.classList.add("show");
    document.querySelector("body").style.overflow = "hidden";
    if (window.innerWidth > 660) titleTag.focus();
});

// ── Cerrar popup ──────────────────────────────────────────────────────────────
closeIcon.addEventListener("click", () => {
    isUpdate = false;
    titleTag.value = descTag.value = "";
    popupBox.classList.remove("show");
    document.querySelector("body").style.overflow = "auto";
});

// ── Mostrar notas en el DOM ───────────────────────────────────────────────────
function showNotes(notes) {
    document.querySelectorAll(".note").forEach(li => li.remove());

    notes.forEach(note => {
        let filterDesc = note.contenido ? note.contenido.replaceAll("\n", "<br/>") : "";
        let fecha = note.fecha_creacion
            ? (() => {
                let d = new Date(note.fecha_creacion);
                return `${months[d.getMonth()]} ${d.getDate()} ${d.getFullYear()}`;
              })()
            : "";

        let liTag = `<li class="note">
                        <div class="details">
                            <p>${note.titulo}</p>
                            <span>${filterDesc}</span>
                        </div>
                        <div class="bottom-content">
                            <span>${fecha}</span>
                            <div class="settings">
                                <i onclick="showMenu(this)" class="uil uil-ellipsis-h"></i>
                                <ul class="menu">
                                    <li onclick="updateNote(${note.id}, '${note.titulo.replaceAll("'","\\'")}', '${filterDesc.replaceAll("'","\\'")}')">
                                        <i class="uil uil-pen"></i>Editar
                                    </li>
                                    <li onclick="deleteNote(${note.id})">
                                        <i class="uil uil-trash"></i>Eliminar
                                    </li>
                                </ul>
                            </div>
                        </div>
                    </li>`;
        addBox.insertAdjacentHTML("afterend", liTag);
    });
}

// ── Cargar notas desde Flask al iniciar ───────────────────────────────────────
async function loadNotes() {
    try {
        const res  = await fetch("/notas/json");
        const data = await res.json();
        showNotes(data);
    } catch (e) {
        console.error("Error cargando notas:", e);
    }
}

loadNotes();

// ── Menú de opciones ──────────────────────────────────────────────────────────
function showMenu(elem) {
    elem.parentElement.classList.add("show");
    document.addEventListener("click", e => {
        if (e.target.tagName !== "I" || e.target !== elem) {
            elem.parentElement.classList.remove("show");
        }
    });
}

// ── Eliminar nota ─────────────────────────────────────────────────────────────
async function deleteNote(noteId) {
    if (!confirm("¿Seguro que quieres eliminar esta nota?")) return;

    try {
        await fetch(`/notas/eliminar/${noteId}`, { method: "POST" });
        loadNotes();
    } catch (e) {
        console.error("Error eliminando nota:", e);
    }
}

// ── Editar nota ───────────────────────────────────────────────────────────────
function updateNote(noteId, title, filterDesc) {
    let description = filterDesc.replaceAll("<br/>", "\r\n");
    updateId = noteId;
    isUpdate = true;
    addBox.click();
    titleTag.value     = title;
    descTag.value      = description;
    popupTitle.innerText = "Editar nota";
    addBtn.innerText     = "Actualizar nota";
}

// ── Guardar / Actualizar nota ─────────────────────────────────────────────────
addBtn.addEventListener("click", async e => {
    e.preventDefault();
    let title       = titleTag.value.trim();
    let description = descTag.value.trim();

    if (!title && !description) return;

    const formData = new FormData();
    formData.append("titulo",    title);
    formData.append("contenido", description);
    formData.append("prioridad", "normal");

    try {
        if (!isUpdate) {
            // Crear nueva nota
            await fetch("/notas/nueva", { method: "POST", body: formData });
        } else {
            // Actualizar nota existente
            await fetch(`/notas/editar/${updateId}`, { method: "POST", body: formData });
            isUpdate = false;
        }

        closeIcon.click();
        loadNotes();

    } catch (err) {
        console.error("Error guardando nota:", err);
    }
});