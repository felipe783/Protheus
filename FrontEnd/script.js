"use strict";

const API = "http://localhost:8000";
const EXTENSOES = [".pdf", ".xml", ".docx", ".odt"];
const TAMANHO_MAXIMO = 10 * 1024 * 1024;

// Campos de core/DocumentPatternsRegex.py, na ordem de leitura de cada documento.
// `colunas` é a largura do quadro numa grade de 6; cada linha soma 6.
const CAMPOS = {
  // NF-e
  numero_nota: { rotulo: "Número da nota", colunas: 3 },
  serie: { rotulo: "Série", colunas: 3 },
  cnpj_emitente: { rotulo: "CNPJ do emitente", colunas: 3, formatar: formatarCnpj },
  valor_total: { rotulo: "Valor total", colunas: 3, formatar: formatarReais, destaque: true },
  chave_acesso: { rotulo: "Chave de acesso", colunas: 6, formatar: formatarChave },

  // Cartão CNPJ
  cnpj: { rotulo: "CNPJ", colunas: 4, formatar: formatarCnpj, destaque: true },
  data_criacao: { rotulo: "Data de abertura", colunas: 2 },
  razao_social: { rotulo: "Razão social", colunas: 6 },
  nome_fantasia: { rotulo: "Nome fantasia", colunas: 6 },
  situacao: { rotulo: "Situação cadastral", colunas: 2 },
  nome_socio: { rotulo: "Sócio-administrador", colunas: 4 },

  // CRLV-e
  placa: { rotulo: "Placa", colunas: 2, formatar: formatarPlaca, destaque: true },
  renavam: { rotulo: "Renavam", colunas: 2, formatar: formatarRenavam },
  licenciamento: { rotulo: "Licenciamento", colunas: 2 },
  marca_modelo: { rotulo: "Marca e modelo", colunas: 4 },
  cor: { rotulo: "Cor", colunas: 2 },
  ano_fabricacao: { rotulo: "Ano de fabricação", colunas: 2 },
  ano_modelo: { rotulo: "Ano do modelo", colunas: 2 },
  combustivel: { rotulo: "Combustível", colunas: 2 },
  chassi: { rotulo: "Chassi", colunas: 3 },
  categoria: { rotulo: "Categoria", colunas: 3 },
  proprietario: { rotulo: "Proprietário", colunas: 6 },
  cpf: { rotulo: "CPF", colunas: 3, formatar: formatarCpf },
  municipio: { rotulo: "Município", colunas: 3 },
};
const ORDEM = Object.keys(CAMPOS);

const el = (id) => document.getElementById(id);
const mesa = el("mesa");
const entrada = el("arquivo");

let envioAtual = null; // AbortController do envio em andamento
let ultimoArquivo = null;
let dadosAtuais = null;

/* Formatação: só para leitura. Se o valor foge do esperado, volta intacto. */

function formatarCnpj(valor) {
  const c = valor.replace(/[.\/-]/g, "");
  // Desde 2026 as 12 primeiras posições podem ter letras
  if (!/^[A-Z0-9]{12}\d{2}$/i.test(c)) return valor;
  return `${c.slice(0, 2)}.${c.slice(2, 5)}.${c.slice(5, 8)}/${c.slice(8, 12)}-${c.slice(12)}`;
}

function formatarCpf(valor) {
  const c = valor.replace(/[.-]/g, "");
  if (!/^\d{11}$/.test(c)) return valor;
  return `${c.slice(0, 3)}.${c.slice(3, 6)}.${c.slice(6, 9)}-${c.slice(9)}`;
}

function formatarReais(valor) {
  // Trabalha sobre o texto para não arredondar centavos
  const partes = /^(\d+)(?:\.(\d{1,2}))?$/.exec(valor);
  if (!partes) return valor;
  const inteiro = partes[1].replace(/\B(?=(\d{3})+$)/g, ".");
  return `R$\u00a0${inteiro},${(partes[2] || "").padEnd(2, "0")}`;
}

function formatarChave(valor) {
  // Inclui o CNPJ do emitente, que pode ter letras
  return /^[A-Z0-9]{44}$/i.test(valor) ? valor.match(/.{4}/g).join(" ") : valor;
}

function formatarPlaca(valor) {
  // Só a placa antiga leva hífen; a Mercosul (ABC1D23) não
  return /^[A-Z]{3}\d{4}$/.test(valor) ? `${valor.slice(0, 3)}-${valor.slice(3)}` : valor;
}

function formatarRenavam(valor) {
  return /^\d{11}$/.test(valor) ? `${valor.slice(0, 10)}-${valor.slice(10)}` : valor;
}

function rotuloDe(campo) {
  if (Object.hasOwn(CAMPOS, campo)) return CAMPOS[campo].rotulo;
  const texto = campo.replaceAll("_", " ");
  return texto.charAt(0).toUpperCase() + texto.slice(1);
}

function comoTexto(valor) {
  return typeof valor === "string" ? valor : JSON.stringify(valor);
}

function estaAusente(valor) {
  return valor === null || valor === undefined || valor === "";
}

function camposEmOrdem(dados) {
  const posicao = (campo) => {
    const i = ORDEM.indexOf(campo);
    return i === -1 ? ORDEM.length : i;
  };
  return Object.entries(dados).sort(([a], [b]) => posicao(a) - posicao(b));
}

/* Escolha do arquivo */

function problemaNoArquivo(arquivo) {
  const ponto = arquivo.name.lastIndexOf(".");
  const extensao = ponto > 0 ? arquivo.name.slice(ponto).toLowerCase() : "";
  if (!EXTENSOES.includes(extensao)) {
    return `“${arquivo.name}” não é PDF, XML, DOCX nem ODT. Escolha um arquivo em um desses formatos.`;
  }
  if (arquivo.size === 0) {
    return `“${arquivo.name}” está vazio. Escolha outro arquivo.`;
  }
  if (arquivo.size > TAMANHO_MAXIMO) {
    return `“${arquivo.name}” passa do limite de 10 MB. Escolha um arquivo menor.`;
  }
  return null;
}

function receber(arquivos) {
  if (arquivos.length === 0) return;
  const problema =
    arquivos.length > 1 ? "Envie um arquivo de cada vez." : problemaNoArquivo(arquivos[0]);
  el("aviso").textContent = problema || "";
  if (!problema) enviar(arquivos[0]);
}

entrada.addEventListener("change", () => {
  const arquivos = [...entrada.files];
  entrada.value = ""; // sem isto, escolher o mesmo arquivo não dispara change
  receber(arquivos);
});

// A página inteira aceita o arquivo: soltar fora da área faria o navegador abri-lo
let camadas = 0;
const temArquivo = (evento) => evento.dataTransfer?.types.includes("Files");

function marcarArraste(ativo) {
  if (!ativo) camadas = 0;
  document.body.classList.toggle("arrastando", ativo);
  el("convite").textContent = ativo ? "Solte para enviar" : "Arraste o arquivo para cá";
}

window.addEventListener("dragenter", (evento) => {
  if (!temArquivo(evento)) return;
  evento.preventDefault();
  camadas += 1;
  marcarArraste(true);
});
window.addEventListener("dragover", (evento) => {
  if (temArquivo(evento)) evento.preventDefault();
});
window.addEventListener("dragleave", (evento) => {
  if (!temArquivo(evento)) return;
  camadas -= 1;
  if (camadas <= 0) marcarArraste(false);
});
window.addEventListener("drop", (evento) => {
  if (!temArquivo(evento)) return;
  evento.preventDefault();
  marcarArraste(false);
  receber([...evento.dataTransfer.files]);
});

/* Envio */

async function enviar(arquivo) {
  envioAtual?.abort();
  const envio = new AbortController();
  envioAtual = envio;
  ultimoArquivo = arquivo;
  mostrarLendo(arquivo);

  let desfecho;
  try {
    desfecho = await consultar(arquivo, envio.signal);
  } catch (erro) {
    if (envio !== envioAtual) return;
    desfecho = { falha: await explicarSemResposta(envio.signal) };
  }

  // Cancelado ou trocado por um envio mais novo: esta resposta não vale mais
  if (envio !== envioAtual) return;
  envioAtual = null;

  if (desfecho.falha) mostrarFalha(desfecho.falha);
  else mostrarResultado(desfecho.dados);
}

async function consultar(arquivo, signal) {
  const corpo = new FormData();
  corpo.append("file", arquivo);
  const resposta = await fetch(`${API}/document/extract`, { method: "POST", body: corpo, signal });
  const texto = await resposta.text();

  let json;
  try {
    json = JSON.parse(texto);
  } catch {
    json = undefined;
  }

  if (!resposta.ok) return { falha: explicarErro(resposta.status, json?.detail) };
  if (json === null || typeof json !== "object" || Array.isArray(json)) {
    return {
      falha: {
        titulo: "A resposta veio em um formato inesperado",
        texto: "A API respondeu, mas não com os campos de um documento.",
        repetir: true,
      },
    };
  }
  return { dados: json };
}

function explicarErro(status, detail) {
  const detalhe = lerDetalhe(detail);
  switch (status) {
    case 413:
      return {
        titulo: "Arquivo grande demais",
        texto: detalhe || "O limite é 10 MB. Envie um arquivo menor.",
      };
    case 415:
      return {
        titulo: "Formato não aceito",
        texto: detalhe || "Envie um arquivo PDF, XML, DOCX ou ODT.",
      };
    case 422:
      return {
        titulo: "Arquivo ilegível",
        texto: detalhe || "Ele pode estar corrompido. Abra-o no computador para conferir e envie de novo.",
      };
    default:
      return {
        titulo: "A API não conseguiu processar o arquivo",
        texto: detalhe ? `${detalhe} (erro ${status})` : `Ela respondeu com o erro ${status}.`,
        repetir: status >= 500,
      };
  }
}

// O FastAPI manda uma lista em `detail` quando a própria requisição é inválida
function lerDetalhe(detail) {
  if (typeof detail === "string") return detail.trim();
  if (Array.isArray(detail)) {
    return detail
      .map((item) => item?.msg)
      .filter((msg) => typeof msg === "string")
      .join("; ");
  }
  return "";
}

// O fetch falha igual com a API desligada e com um erro 500 sem cabeçalhos CORS.
// Uma consulta no-cors separa os dois casos: ela só falha se ninguém responder.
async function explicarSemResposta(signal) {
  try {
    await fetch(`${API}/openapi.json`, { mode: "no-cors", cache: "no-store", signal });
    return {
      titulo: "O envio não foi concluído",
      texto:
        `A API está ligada, mas o navegador não recebeu a resposta. Veja o erro no terminal da API ` +
        `e confira se o endereço desta página começa com http://localhost.`,
      repetir: true,
    };
  } catch {
    return {
      titulo: "A API está fora do ar",
      texto: `Nada respondeu em ${API}.`,
      comando: true,
      repetir: true,
    };
  }
}

el("cancelar").addEventListener("click", () => {
  envioAtual?.abort();
  envioAtual = null;
  mostrarEnvio(null);
  mesa.classList.remove("dividida");
  anunciar("Envio cancelado.");
  entrada.focus();
});

el("tentar").addEventListener("click", () => {
  if (ultimoArquivo) enviar(ultimoArquivo);
});

/* Estados da tela */

function anunciar(mensagem) {
  el("anuncio").textContent = mensagem;
}

function limparResposta() {
  dadosAtuais = null;
  el("resultado").hidden = true;
  el("falha").hidden = true;
  mesa.classList.remove("com-amarela", "com-rosa");
}

function mostrarLendo(arquivo) {
  limparResposta();
  el("aviso").textContent = "";
  el("arquivo-atual").hidden = true;
  el("envio").hidden = true;
  el("lendo-nome").textContent = arquivo.name;
  el("lendo").hidden = false;
  anunciar(`Lendo ${arquivo.name}.`);
  el("cancelar").focus({ preventScroll: true });
}

function mostrarEnvio(rotulo) {
  el("lendo").hidden = true;
  el("envio").hidden = false;
  el("arquivo-atual").hidden = !rotulo;
  if (rotulo) {
    el("arquivo-rotulo").textContent = rotulo;
    el("arquivo-nome").textContent = ultimoArquivo.name;
  }
  el("rotulo-escolher").textContent = rotulo ? "Enviar outro documento" : "Escolher arquivo";
}

function destacarVia(via, classe, titulo) {
  anunciar("");
  mesa.classList.add("dividida", classe);
  via.hidden = false;
  titulo.focus({ preventScroll: true });
  if (via.getBoundingClientRect().top > window.innerHeight / 3 || window.scrollY > 0) {
    via.scrollIntoView({ block: "start" });
  }
}

function mostrarResultado(dados) {
  dadosAtuais = dados;
  const campos = camposEmOrdem(dados);
  const achados = campos.filter(([, valor]) => !estaAusente(valor)).length;
  const vazio = campos.length === 0;

  mostrarEnvio("Arquivo lido");
  el("titulo-resultado").textContent = tituloDoResultado(achados, campos.length);
  el("acoes").hidden = achados === 0;
  el("vazio").hidden = !vazio;
  el("campos").hidden = vazio;
  el("campos").replaceChildren(...campos.map(([campo, valor]) => criarQuadro(campo, valor)));
  el("nota-formato").hidden = !campos.some(([campo, valor]) => foiFormatado(campo, valor));
  destacarVia(el("resultado"), "com-amarela", el("titulo-resultado"));
}

function tituloDoResultado(achados, total) {
  if (total === 0) return "Nenhum campo extraído";
  if (achados === 0) return `Nenhum dos ${total} campos foi encontrado`;
  if (achados < total) return `${achados} de ${total} campos encontrados`;
  return total === 1 ? "1 campo encontrado" : `${total} campos encontrados`;
}

function mostrarFalha({ titulo, texto, comando = false, repetir = false }) {
  mostrarEnvio("Arquivo não lido");
  el("titulo-falha").textContent = titulo;
  el("falha-texto").textContent = texto;
  el("falha-comando").hidden = !comando;
  el("tentar").hidden = !repetir;
  destacarVia(el("falha"), "com-rosa", el("titulo-falha"));
}

/* Quadros de campo */

function paraLeitura(campo, valor) {
  const texto = comoTexto(valor);
  const formatar = Object.hasOwn(CAMPOS, campo) && CAMPOS[campo].formatar;
  return formatar ? formatar(texto) : texto;
}

function foiFormatado(campo, valor) {
  return !estaAusente(valor) && paraLeitura(campo, valor) !== comoTexto(valor);
}

function criar(tag, texto, classe) {
  const no = document.createElement(tag);
  if (texto) no.textContent = texto;
  if (classe) no.className = classe;
  return no;
}

function criarQuadro(campo, valor) {
  const definicao = Object.hasOwn(CAMPOS, campo) ? CAMPOS[campo] : {};
  const rotulo = rotuloDe(campo);
  const quadro = criar("div", "", "quadro");
  quadro.style.setProperty("--colunas", definicao.colunas || 6);

  const termo = criar("dt");
  termo.append(criar("span", rotulo));
  const descricao = criar("dd");
  quadro.append(termo, descricao);

  if (estaAusente(valor)) {
    quadro.classList.add("ausente");
    descricao.append(criar("span", valor === "" ? "Em branco" : "Não encontrado"));
    return quadro;
  }

  quadro.classList.toggle("destaque", Boolean(definicao.destaque));
  descricao.append(criar("span", paraLeitura(campo, valor)));

  const botao = criar("button", "", "copiar");
  const acao = criar("span", "Copiar");
  botao.type = "button";
  botao.append(acao, criar("span", ` ${rotulo}`, "so-leitor"));
  botao.addEventListener("click", () => copiarCom(botao, acao, comoTexto(valor), rotulo));
  descricao.append(botao);
  return quadro;
}

/* Copiar e baixar */

async function copiarCom(botao, alvo, texto, nome) {
  const copiou = await copiar(texto);
  alvo.dataset.original ??= alvo.textContent;
  alvo.textContent = copiou ? "Copiado" : "Não copiou";
  botao.classList.toggle("feito", copiou);
  anunciar(copiou ? `Copiado: ${nome}.` : `Não foi possível copiar ${nome}. Selecione o valor e copie manualmente.`);

  clearTimeout(botao.espera);
  botao.espera = setTimeout(() => {
    alvo.textContent = alvo.dataset.original;
    botao.classList.remove("feito");
    anunciar("");
  }, 2000);
}

async function copiar(texto) {
  try {
    await navigator.clipboard.writeText(texto);
    return true;
  } catch {
    // Sem a Clipboard API (página fora de localhost/https), usa a cópia por seleção
    const foco = document.activeElement;
    const area = criar("textarea", "", "so-leitor");
    area.value = texto;
    document.body.append(area);
    area.select();
    const copiou = document.execCommand("copy");
    area.remove();
    foco?.focus({ preventScroll: true });
    return copiou;
  }
}

el("copiar-tudo").addEventListener("click", (evento) => {
  const linhas = camposEmOrdem(dadosAtuais).map(([campo, valor]) => {
    const texto = valor === "" ? "(em branco)" : estaAusente(valor) ? "(não encontrado)" : comoTexto(valor);
    return `${rotuloDe(campo)}: ${texto}`;
  });
  copiarCom(evento.currentTarget, evento.currentTarget, linhas.join("\n"), "todos os campos");
});

el("baixar").addEventListener("click", () => {
  const conteudo = new Blob([JSON.stringify(dadosAtuais, null, 2)], { type: "application/json" });
  const link = criar("a");
  link.href = URL.createObjectURL(conteudo);
  link.download = `${ultimoArquivo.name.replace(/\.[^.]+$/, "")}-dados.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  anunciar(`Baixado: ${link.download}.`);
});
