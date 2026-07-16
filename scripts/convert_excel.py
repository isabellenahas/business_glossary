#!/usr/bin/env python3
"""Converte o Cadastro Mestre do Business Glossary em JSON para o site.

Uso:
  python scripts/convert_excel.py --input "01_BG_Cadastro_Mestre.xlsx" --output data/processed/public
  python scripts/convert_excel.py --input "01_BG_Cadastro_Mestre.xlsx" --output data/processed/demo --demo

Segurança:
- O modo padrão exporta apenas registros com Publicar=Sim e Nivel_Confidencialidade=Público.
- O modo --demo inclui registros de demonstração e marca o manifesto como demoMode=true.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable

try:
    from openpyxl import load_workbook
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Dependência ausente. Execute: pip install -r scripts/requirements.txt") from exc

CONTRACT_VERSION = "1.0.0"

SHEETS = {
    "conceitos": "01_Conceitos",
    "processos": "02_Processos",
    "conceito_processo": "03_Conceito_Processo",
    "conceito_dominio": "04_Conceito_Dominio",
    "conceito_area": "05_Conceito_Area",
    "conceito_sistema": "06_Conceito_Sistema",
    "conceito_indicador": "07_Conceito_Indicador",
    "relacoes_conceitos": "08_Relacoes_Conceitos",
    "processo_area": "09_Processo_Area",
    "processo_sistema": "10_Processo_Sistema",
    "processo_documento": "11_Processo_Documento",
    "jornada_conteudo": "12_Jornada_Conceito",
    "dominios": "13_Dominios",
    "categorias": "14_Categorias",
    "areas": "15_Areas",
    "cargos": "16_Cargos",
    "sistemas": "17_Sistemas",
    "indicadores": "18_Indicadores",
    "jornadas": "19_Jornadas",
    "tipos_documento": "20_Tipos_Documento",
}


def clean(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, str):
        value = value.strip()
        return value if value else None
    return value


def bool_pt(value: Any) -> bool:
    return str(value or "").strip().casefold() in {"sim", "s", "true", "verdadeiro", "1"}


def split_multi(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [item.strip() for item in str(value).split(";") if item.strip()]


def camel(name: str) -> str:
    parts = re.split(r"_+", name)
    return parts[0].lower() + "".join(part[:1].upper() + part[1:] for part in parts[1:])


def read_sheet(ws) -> list[dict[str, Any]]:
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(v).strip() if v is not None else "" for v in rows[0]]
    out: list[dict[str, Any]] = []
    for row in rows[1:]:
        item = {headers[i]: clean(row[i]) for i in range(min(len(headers), len(row))) if headers[i]}
        first_id = next((v for k, v in item.items() if k.startswith("ID_") and v), None)
        if first_id is None:
            continue
        out.append(item)
    return out


def load_all(path: Path) -> dict[str, list[dict[str, Any]]]:
    wb = load_workbook(path, data_only=True, read_only=True)
    missing = [name for name in SHEETS.values() if name not in wb.sheetnames]
    if missing:
        raise ValueError(f"Abas ausentes: {', '.join(missing)}")
    return {key: read_sheet(wb[sheet]) for key, sheet in SHEETS.items()}


def by_id(rows: Iterable[dict[str, Any]], id_field: str) -> dict[str, dict[str, Any]]:
    return {str(r[id_field]): r for r in rows if r.get(id_field)}


def safe_public(row: dict[str, Any], demo: bool) -> bool:
    if demo:
        return True
    return bool_pt(row.get("Publicar")) and str(row.get("Nivel_Confidencialidade") or "").casefold() == "público"


def ref(id_value: Any, lookup: dict[str, dict[str, Any]], name_field: str) -> dict[str, Any] | None:
    if not id_value:
        return None
    key = str(id_value)
    obj = lookup.get(key)
    return {"id": key, "nome": obj.get(name_field) if obj else None}


def convert(input_path: Path, output_dir: Path, demo: bool) -> dict[str, Any]:
    data = load_all(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    dominios = by_id(data["dominios"], "ID_Dominio")
    categorias = by_id(data["categorias"], "ID_Categoria")
    areas = by_id(data["areas"], "ID_Area")
    cargos = by_id(data["cargos"], "ID_Cargo")
    sistemas = by_id(data["sistemas"], "ID_Sistema")
    indicadores = by_id(data["indicadores"], "ID_Indicador")
    jornadas = by_id(data["jornadas"], "ID_Jornada")

    # Relações agrupadas
    cp_by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    cp_by_process: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["conceito_processo"]:
        cp_by_concept[str(r["ID_Conceito"])].append(r)
        cp_by_process[str(r["ID_Processo"])].append(r)

    cd_by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["conceito_dominio"]:
        cd_by_concept[str(r["ID_Conceito"])].append(r)

    ca_by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["conceito_area"]:
        ca_by_concept[str(r["ID_Conceito"])].append(r)

    cs_by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["conceito_sistema"]:
        cs_by_concept[str(r["ID_Conceito"])].append(r)

    ci_by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["conceito_indicador"]:
        ci_by_concept[str(r["ID_Conceito"])].append(r)

    rc_by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["relacoes_conceitos"]:
        rc_by_concept[str(r["ID_Conceito_Origem"])].append(r)

    pa_by_process: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["processo_area"]:
        pa_by_process[str(r["ID_Processo"])].append(r)

    ps_by_process: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["processo_sistema"]:
        ps_by_process[str(r["ID_Processo"])].append(r)

    docs_by_process: dict[str, list[dict[str, Any]]] = defaultdict(list)
    documents_out: list[dict[str, Any]] = []
    for r in data["processo_documento"]:
        d = {
            "id": r.get("ID_Documento"),
            "processoId": r.get("ID_Processo"),
            "tipo": r.get("Tipo_Documento"),
            "nome": r.get("Nome_Documento"),
            "descricao": r.get("Descricao"),
            "versao": r.get("Versao"),
            "status": r.get("Status_Documento"),
            "dataPublicacao": r.get("Data_Publicacao"),
            "dataUltimaRevisao": r.get("Data_Ultima_Revisao"),
            "linkOficial": r.get("Link_SharePoint") if str(r.get("Link_SharePoint") or "").startswith("http") else None,
            "linkVisual": r.get("Link_Visual_Publico") if str(r.get("Link_Visual_Publico") or "").startswith("http") else None,
            "formatoFonte": r.get("Formato_Fonte"),
            "formatoVisual": r.get("Formato_Visual"),
            "confidencialidade": r.get("Nivel_Confidencialidade"),
            "owner": ref(r.get("Cargo_Owner"), cargos, "Nome_Cargo"),
            "ativo": bool_pt(r.get("Ativo")),
            "observacoes": r.get("Observacoes"),
        }
        documents_out.append(d)
        docs_by_process[str(r.get("ID_Processo"))].append(d)

    journey_items: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in data["jornada_conteudo"]:
        item = {
            "tipoConteudo": r.get("Tipo_Conteudo"),
            "conteudoId": r.get("ID_Conteudo"),
            "ordem": r.get("Ordem_Leitura"),
            "tituloEtapa": r.get("Titulo_Etapa"),
            "motivoLeitura": r.get("Motivo_Leitura"),
            "descricaoEtapa": r.get("Descricao_Etapa"),
            "tempoEstimadoMinutos": r.get("Tempo_Estimado_Minutos"),
            "obrigatorio": bool_pt(r.get("Obrigatorio")),
            "ativo": bool_pt(r.get("Ativo")),
        }
        journey_items[str(r.get("ID_Jornada"))].append(item)

    conceitos_out: list[dict[str, Any]] = []
    for r in data["conceitos"]:
        if not safe_public(r, demo):
            continue
        cid = str(r["ID_Conceito"])
        concept = {
            "id": cid,
            "termoOficial": r.get("Termo_Oficial"),
            "nomeCurto": r.get("Nome_Curto"),
            "sigla": r.get("Sigla"),
            "definicaoOficial": r.get("Definicao_Oficial"),
            "explicacaoSimplificada": r.get("Explicacao_Simplificada"),
            "contextoUso": r.get("Contexto_Uso"),
            "exemploConcreto": r.get("Exemplo_Concreto"),
            "contraexemplo": r.get("Contraexemplo"),
            "dominioPrincipal": ref(r.get("ID_Dominio_Principal"), dominios, "Nome_Dominio"),
            "categoriaPrincipal": ref(r.get("ID_Categoria_Principal"), categorias, "Nome_Categoria"),
            "areaResponsavel": ref(r.get("ID_Area_Responsavel"), areas, "Nome_Area"),
            "cargoOwner": ref(r.get("ID_Cargo_Owner"), cargos, "Nome_Cargo"),
            "cargoAprovador": ref(r.get("ID_Cargo_Aprovador"), cargos, "Nome_Cargo"),
            "cargoEspecialista": ref(r.get("ID_Cargo_Especialista"), cargos, "Nome_Cargo"),
            "fonte": {"descricao": r.get("Fonte_Definicao"), "link": r.get("Link_Fonte") if str(r.get("Link_Fonte") or "").startswith("http") else None},
            "confidencialidade": r.get("Nivel_Confidencialidade"),
            "criticidade": r.get("Criticidade"),
            "status": r.get("Status"),
            "versao": str(r.get("Versao")) if r.get("Versao") is not None else None,
            "dataCriacao": r.get("Data_Criacao"),
            "dataUltimaRevisao": r.get("Data_Ultima_Revisao"),
            "autorCadastro": r.get("Autor_Cadastro"),
            "observacoes": r.get("Observacoes"),
            "tags": split_multi(r.get("Tags_Busca")),
            "nomesAnteriores": split_multi(r.get("Nomes_Anteriores")),
            "obsolescencia": {
                "substitutoId": r.get("ID_Conceito_Substituto"),
                "motivo": r.get("Motivo_Obsolescencia"),
                "data": r.get("Data_Obsolescencia"),
            },
            "publicar": bool_pt(r.get("Publicar")),
            "completude": r.get("Completude_Percentual"),
            "alertasQualidade": split_multi(r.get("Alertas_Qualidade")),
            "dataAtualizacaoRegistro": r.get("Data_Atualizacao_Registro"),
            "dominiosRelacionados": [
                {"id": x.get("ID_Dominio"), "nome": dominios.get(str(x.get("ID_Dominio")), {}).get("Nome_Dominio"), "tipoVinculo": x.get("Tipo_Vinculo"), "ordem": x.get("Ordem_Exibicao")}
                for x in cd_by_concept[cid] if bool_pt(x.get("Ativo"))
            ],
            "areasRelacionadas": [
                {"id": x.get("ID_Area"), "nome": areas.get(str(x.get("ID_Area")), {}).get("Nome_Area"), "papel": x.get("Papel_Area"), "intensidadeUso": x.get("Intensidade_Uso")}
                for x in ca_by_concept[cid] if bool_pt(x.get("Ativo"))
            ],
            "processosRelacionados": [
                {"id": x.get("ID_Processo"), "tipoUso": x.get("Tipo_Uso"), "obrigatoriedade": x.get("Obrigatoriedade"), "ordem": x.get("Ordem_No_Processo"), "descricao": x.get("Descricao_Relacao")}
                for x in cp_by_concept[cid] if bool_pt(x.get("Ativo"))
            ],
            "sistemasRelacionados": [
                {"id": x.get("ID_Sistema"), "nome": sistemas.get(str(x.get("ID_Sistema")), {}).get("Nome_Sistema"), "campo": x.get("Nome_Campo_Sistema"), "modulo": x.get("Modulo"), "tipoRelacao": x.get("Tipo_Relacao")}
                for x in cs_by_concept[cid] if bool_pt(x.get("Ativo"))
            ],
            "indicadoresRelacionados": [
                {"id": x.get("ID_Indicador"), "nome": indicadores.get(str(x.get("ID_Indicador")), {}).get("Nome_Indicador"), "papel": x.get("Papel_Conceito")}
                for x in ci_by_concept[cid] if bool_pt(x.get("Ativo"))
            ],
            "termosRelacionados": [
                {"id": x.get("ID_Conceito_Destino"), "tipoRelacao": x.get("Tipo_Relacao"), "descricao": x.get("Descricao_Relacao"), "bidirecional": bool_pt(x.get("Bidirecional"))}
                for x in rc_by_concept[cid] if bool_pt(x.get("Ativo"))
            ],
            "jornadas": [jid for jid, items in journey_items.items() if any(i["tipoConteudo"] == "Conceito" and i["conteudoId"] == cid and i["ativo"] for i in items)],
        }
        conceitos_out.append(concept)

    processos_out: list[dict[str, Any]] = []
    for r in data["processos"]:
        if not safe_public(r, demo):
            continue
        pid = str(r["ID_Processo"])
        process = {
            "id": pid,
            "nome": r.get("Nome_Processo"),
            "nomeCurto": r.get("Nome_Curto"),
            "objetivo": r.get("Objetivo"),
            "escopo": r.get("Escopo"),
            "eventoInicio": r.get("Evento_Inicio"),
            "eventoTermino": r.get("Evento_Termino"),
            "entradas": split_multi(r.get("Entradas")),
            "saidas": split_multi(r.get("Saidas")),
            "clienteProcesso": r.get("Cliente_Processo"),
            "fornecedorProcesso": r.get("Fornecedor_Processo"),
            "dominioPrincipal": ref(r.get("ID_Dominio_Principal"), dominios, "Nome_Dominio"),
            "categoria": ref(r.get("ID_Categoria"), categorias, "Nome_Categoria"),
            "areaResponsavel": ref(r.get("ID_Area_Responsavel"), areas, "Nome_Area"),
            "cargoOwner": ref(r.get("ID_Cargo_Owner"), cargos, "Nome_Cargo"),
            "areasParticipantesResumo": split_multi(r.get("Areas_Participantes_Resumo")),
            "sistemasResumo": split_multi(r.get("Sistemas_Resumo")),
            "politicasAplicaveis": split_multi(r.get("Politicas_Aplicaveis")),
            "indicadoresResumo": split_multi(r.get("Indicadores_Resumo")),
            "riscosResumo": split_multi(r.get("Riscos_Resumo")),
            "controlesResumo": split_multi(r.get("Controles_Resumo")),
            "sla": {"prazo": r.get("SLA_Prazo"), "unidade": r.get("Unidade_SLA")},
            "status": r.get("Status_Processo"),
            "versao": str(r.get("Versao_Processo")) if r.get("Versao_Processo") is not None else None,
            "dataCriacao": r.get("Data_Criacao"),
            "dataUltimaRevisao": r.get("Data_Ultima_Revisao"),
            "autorCadastro": r.get("Autor_Cadastro"),
            "linkDocumentoOficial": r.get("Link_Documento_Oficial") if str(r.get("Link_Documento_Oficial") or "").startswith("http") else None,
            "artefatos": {
                "sipoc": bool_pt(r.get("Possui_SIPOC")),
                "asIs": bool_pt(r.get("Possui_AS_IS")),
                "toBe": bool_pt(r.get("Possui_TO_BE")),
                "raci": bool_pt(r.get("Possui_RACI")),
                "pop": bool_pt(r.get("Possui_POP")),
                "bg": bool_pt(r.get("Possui_BG")),
                "naoAplicaveis": split_multi(r.get("Artefatos_Nao_Aplicaveis")),
                "justificativaNaoAplicavel": r.get("Justificativa_Nao_Aplicavel"),
            },
            "confidencialidade": r.get("Nivel_Confidencialidade"),
            "publicar": bool_pt(r.get("Publicar")),
            "completude": r.get("Completude_Percentual"),
            "alertasQualidade": split_multi(r.get("Alertas_Qualidade")),
            "observacoes": r.get("Observacoes"),
            "conceitosRelacionados": [
                {"id": x.get("ID_Conceito"), "tipoUso": x.get("Tipo_Uso"), "obrigatoriedade": x.get("Obrigatoriedade"), "ordem": x.get("Ordem_No_Processo"), "descricao": x.get("Descricao_Relacao")}
                for x in cp_by_process[pid] if bool_pt(x.get("Ativo"))
            ],
            "areasRelacionadas": [
                {"id": x.get("ID_Area"), "nome": areas.get(str(x.get("ID_Area")), {}).get("Nome_Area"), "papelRaci": x.get("Papel_RACI"), "etapa": x.get("Etapa_Processo")}
                for x in pa_by_process[pid] if bool_pt(x.get("Ativo"))
            ],
            "sistemasRelacionados": [
                {"id": x.get("ID_Sistema"), "nome": sistemas.get(str(x.get("ID_Sistema")), {}).get("Nome_Sistema"), "papel": x.get("Papel_Sistema"), "etapa": x.get("Etapa_Processo")}
                for x in ps_by_process[pid] if bool_pt(x.get("Ativo"))
            ],
            "documentos": docs_by_process[pid],
            "jornadas": [jid for jid, items in journey_items.items() if any(i["tipoConteudo"] == "Processo" and i["conteudoId"] == pid and i["ativo"] for i in items)],
        }
        processos_out.append(process)

    def simple_rows(rows: list[dict[str, Any]], id_field: str) -> list[dict[str, Any]]:
        return [{camel(k): v for k, v in r.items()} for r in rows if r.get(id_field)]

    jornadas_out = []
    for r in data["jornadas"]:
        jid = str(r["ID_Jornada"])
        jornadas_out.append({
            "id": jid,
            "nome": r.get("Nome_Jornada"),
            "descricao": r.get("Descricao"),
            "publicoAlvo": r.get("Publico_Alvo"),
            "objetivo": r.get("Objetivo"),
            "ordemExibicao": r.get("Ordem_Exibicao"),
            "ativo": bool_pt(r.get("Ativo")),
            "observacoes": r.get("Observacoes"),
            "itens": sorted(journey_items[jid], key=lambda x: (x.get("ordem") is None, x.get("ordem") or 9999)),
        })

    files = {
        "conceitos.json": conceitos_out,
        "processos.json": processos_out,
        "dominios.json": simple_rows(data["dominios"], "ID_Dominio"),
        "categorias.json": simple_rows(data["categorias"], "ID_Categoria"),
        "areas.json": simple_rows(data["areas"], "ID_Area"),
        "cargos.json": simple_rows(data["cargos"], "ID_Cargo"),
        "sistemas.json": simple_rows(data["sistemas"], "ID_Sistema"),
        "indicadores.json": simple_rows(data["indicadores"], "ID_Indicador"),
        "jornadas.json": jornadas_out,
        "documentos.json": documents_out,
        "relacionamentos.json": {
            "conceitoProcesso": simple_rows(data["conceito_processo"], "ID_Relacao"),
            "conceitoDominio": simple_rows(data["conceito_dominio"], "ID_Relacao"),
            "conceitoArea": simple_rows(data["conceito_area"], "ID_Relacao"),
            "conceitoSistema": simple_rows(data["conceito_sistema"], "ID_Relacao"),
            "conceitoIndicador": simple_rows(data["conceito_indicador"], "ID_Relacao"),
            "conceitoConceito": simple_rows(data["relacoes_conceitos"], "ID_Relacao"),
            "processoArea": simple_rows(data["processo_area"], "ID_Relacao"),
            "processoSistema": simple_rows(data["processo_sistema"], "ID_Relacao"),
            "jornadaConteudo": simple_rows(data["jornada_conteudo"], "ID_Relacao"),
        },
    }

    search_index = []
    for c in conceitos_out:
        search_index.append({
            "id": c["id"], "tipo": "conceito", "titulo": c["termoOficial"], "sigla": c["sigla"],
            "descricao": c["explicacaoSimplificada"] or c["definicaoOficial"], "dominio": (c["dominioPrincipal"] or {}).get("nome"),
            "tags": c["tags"], "url": f"conceito.html?id={c['id']}"
        })
    for p in processos_out:
        search_index.append({
            "id": p["id"], "tipo": "processo", "titulo": p["nome"], "sigla": None,
            "descricao": p["objetivo"], "dominio": (p["dominioPrincipal"] or {}).get("nome"),
            "tags": [], "url": f"processo.html?id={p['id']}"
        })
    files["search-index.json"] = search_index

    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    manifest = {
        "contractVersion": CONTRACT_VERSION,
        "generatedAt": generated_at,
        "sourceFile": input_path.name,
        "demoMode": demo,
        "publicationRule": "demo: todos os exemplos; produção: Publicar=Sim e Nivel_Confidencialidade=Público",
        "counts": {"conceitos": len(conceitos_out), "processos": len(processos_out), "dominios": len(data["dominios"]), "jornadas": len(jornadas_out)},
        "files": sorted(files.keys()),
    }
    files["manifest.json"] = manifest

    for filename, payload in files.items():
        (output_dir / filename).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Converte o Cadastro Mestre do BG em JSON.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--demo", action="store_true", help="Inclui registros não públicos e ativa aviso de demonstração.")
    args = parser.parse_args()
    try:
        manifest = convert(args.input, args.output, args.demo)
    except Exception as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
