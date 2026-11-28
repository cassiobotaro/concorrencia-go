// Põe um botão "Copiar" em cada bloco de código do site. O botão nasce aqui, e
// não no shortcode, para não aparecer no PDF nem no EPUB, que não rodam scripts.
(function () {
  // navigator.clipboard só existe em https e em localhost.
  if (!navigator.clipboard) {
    return;
  }
  document.querySelectorAll(".markdown .highlight").forEach(function (bloco) {
    const botao = document.createElement("button");
    botao.type = "button";
    botao.className = "copiar";
    botao.textContent = "Copiar";
    botao.addEventListener("click", function () {
      const codigo = bloco.querySelector("pre").textContent;
      navigator.clipboard.writeText(codigo).then(function () {
        botao.textContent = "Copiado";
        setTimeout(function () {
          botao.textContent = "Copiar";
        }, 2000);
      });
    });
    bloco.appendChild(botao);
  });
})();
