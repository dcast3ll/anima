// Favoritos persistentes en localStorage (sin backend).
const CLAVE = "anima:favoritos";

const leerFavoritos = () => {
  try {
    const datos = JSON.parse(localStorage.getItem(CLAVE));
    return Array.isArray(datos) ? datos.map(String) : [];
  } catch (error) {
    return [];
  }
};

let favoritos = leerFavoritos();

const guardarFavoritos = () => {
  localStorage.setItem(CLAVE, JSON.stringify(favoritos));
};

const refrescarFiltro = () => {
  if (typeof window.aplicarFiltrosCatalogo === "function") {
    window.aplicarFiltrosCatalogo();
  }
};

const pintarBoton = (boton, activo) => {
  boton.classList.toggle("is-fav", activo);
  boton.setAttribute("aria-pressed", String(activo));
  boton.setAttribute(
    "aria-label",
    activo ? "Quitar de favoritas" : "Marcar como favorita"
  );
  const icono = boton.querySelector(".favorito-icono");
  if (icono) icono.textContent = activo ? "♥" : "♡";
};

document.querySelectorAll(".favorito").forEach((boton) => {
  const id = String(boton.dataset.id);
  let activo = favoritos.includes(id);
  pintarBoton(boton, activo);

  boton.addEventListener("click", (evento) => {
    evento.preventDefault();
    evento.stopPropagation();
    activo = !activo;

    if (activo) {
      if (!favoritos.includes(id)) favoritos.push(id);
    } else {
      favoritos = favoritos.filter((favorito) => favorito !== id);
    }

    guardarFavoritos();
    pintarBoton(boton, activo);
    refrescarFiltro();
  });
});

// Refresca el filtro tras aplicar el estado inicial de favoritos.
refrescarFiltro();
