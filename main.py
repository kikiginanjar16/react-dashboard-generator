#!/usr/bin/env python3
# generate_dashboard.py
# Create a single-file React (TypeScript) dashboard.tsx from a JSON schema.
# Assumptions:
#   - antd and react-apexcharts are installed
#   - schema has "layout" and "widgets" as shown in provided examples
#
# Usage:
#   python generate_dashboard.py --in schema.json --out dashboard.tsx
#
# Schema highlights:
# - Widget types: "kpi", "chart", "table", "text"
# - Chart: {"chart":"bar|line|area|donut|pie|radar", "series":[...], "categories":[...], "labels":[...], "options":{...} }
# - KPI: {"format":{"type":"currency|number|percent", "currency":"IDR"}, "prefix":"Rp", "suffix":"/mo", "icon":"💹"}
# - Table columns support "type": "currency" | "date" | "percent" | "number" with optional "currency"
# - Column sizing via "col": {"xs":24, "md":12, ... , "order": 1}
#
import argparse, json
from pathlib import Path

def deep_merge(a, b):
    """Recursively merge dict b into a (returns new dict)."""
    if not isinstance(a, dict) or not isinstance(b, dict):
        return b
    out = dict(a)
    for k, v in b.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out

def col_props_str(col, default_col):
    col = col or {}
    merged = dict(default_col or {})
    merged.update({k:v for k,v in col.items() if k in ["xs","sm","md","lg","xl"]})
    props = []
    for bp in ["xs","sm","md","lg","xl"]:
        if bp in merged:
            props.append(f'{bp}={{'+str(merged[bp])+'}}')
    style = ""
    order = col.get("order")
    if order is not None:
        style = f' style={{'+f'{{ "order": {order} }}'+'}}'
    return " ".join(props) + style

def build_vars_from_widgets(widgets):
    """Return TS lines that declare const options_X / series_X / columns_X / data_X."""
    lines = []
    for w in widgets:
        if w.get("type") == "chart":
            cid = w["id"]
            ctype = w.get("chart","line")
            title = w.get("title","Chart")
            base = {"chart": {"type": ctype, "height": 300}, "title": {"text": title, "align":"left"}}
            if ctype in ["bar","line","area"]:
                base = deep_merge(base, {"chart":{"toolbar":{"show":False}}, "dataLabels":{"enabled":False}, "xaxis":{"categories": w.get("categories", [])}})
                if ctype != "bar":
                    base = deep_merge(base, {"stroke":{"curve":"smooth"}})
            elif ctype in ["donut","pie"]:
                base = deep_merge(base, {"labels": w.get("labels", []), "legend":{"position":"bottom"}})
            elif ctype == "radar":
                base = deep_merge(base, {"xaxis":{"categories": w.get("categories", [])}})
            user_opts = w.get("options", {})
            options = deep_merge(base, user_opts)
            lines.append(f"const options_{cid} = "+json.dumps(options)+" as any;")
            lines.append(f"const series_{cid} = "+json.dumps(w.get("series", []))+" as any;")
        if w.get("type") == "table":
            cid = w["id"]
            cols = []
            for c in w.get("columns", []):
                t = c.get("type")
                title = c.get("title", c.get("dataIndex"))
                di = c.get("dataIndex")
                if t == "currency":
                    cur = c.get("currency","IDR")
                    cols.append('{ title: "'+title+'", dataIndex: "'+di+'", key: "'+di+'", render: (val:number) => formatCurrency(val, "'+cur+'") }')
                elif t == "date":
                    cols.append('{ title: "'+title+'", dataIndex: "'+di+'", key: "'+di+'", render: (val:string) => formatDate(val) }')
                elif t == "percent":
                    cols.append('{ title: "'+title+'", dataIndex: "'+di+'", key: "'+di+'", render: (val:number) => (val!=null ? `${(val*100).toFixed(2)}%` : "") }')
                elif t == "number":
                    cols.append('{ title: "'+title+'", dataIndex: "'+di+'", key: "'+di+'", render: (val:number) => (val!=null ? val.toLocaleString("id-ID") : "") }')
                else:
                    cols.append('{ title: "'+title+'", dataIndex: "'+di+'", key: "'+di+'" }')
            lines.append(f"const columns_{cid} = [")
            for i, cl in enumerate(cols):
                lines.append("  "+cl+("," if i < len(cols)-1 else ""))
            lines.append("] as any;")
            lines.append(f"const data_{cid} = "+json.dumps(w.get("data", []))+" as any;")
    return lines

def build_component(schema):
    layout = schema.get("layout", {})
    container = layout.get("container", {})
    row = layout.get("row", {})
    default_col = layout.get("defaultCol", {})
    widgets = schema.get("widgets", [])

    max_w = container.get("maxWidth", 1200)
    g = row.get("gutter",[16,16])
    wrap = "true" if row.get("wrap",True) else "false"
    justify = row.get("justify","start")
    align = row.get("align","top")

    lines = []
    # imports + helpers
    lines += [
        'import React from "react";',
        'import ReactApexChart from "react-apexcharts";',
        'import { Row, Col, Card, Typography, Table, Statistic } from "antd";',
        '',
        'const { Title, Paragraph } = Typography;',
        '',
        'function formatCurrency(value: number, currency: string = "IDR") {',
        '  try {',
        '    return new Intl.NumberFormat("id-ID", { style: "currency", currency }).format(value);',
        '  } catch {',
        '    return value.toLocaleString("id-ID");',
        '  }',
        '}',
        '',
        'function formatDate(value: string) {',
        '  try { return new Date(value).toLocaleDateString("id-ID"); }',
        '  catch { return value as any; }',
        '}',
        ''
    ]

    # declare consts from widgets
    lines += build_vars_from_widgets(widgets)
    lines += ["", "const Dashboard: React.FC = () => {", "  return ("]
    lines += [f'    <div style={{ maxWidth: {max_w}, margin: "0 auto", padding: 16 }}>']
    lines += [f'      <Row gutter={[{g[0]}, {g[1]}]} wrap={wrap} justify="{justify}" align="{align}">']

    # render each widget
    for w in widgets:
        col_props = col_props_str(w.get("col"), default_col)
        lines.append(f"        <Col {col_props}>")
        t = w.get("type")

        if t == "kpi":
            title = w.get("title","KPI")
            value = w.get("value",0)
            fmt = (w.get("format") or {})
            fmt_type = fmt.get("type")
            currency = fmt.get("currency","IDR")
            prefix = w.get("prefix", "")
            suffix = w.get("suffix", "")
            icon = w.get("icon", "")
            # Build prefix JSX
            prefix_jsx = ""
            parts = []
            if icon:
                parts.append(f'<span style={{fontSize: 18, marginRight: 8}}>{icon}</span>')
            if prefix:
                parts.append(f'<span>{prefix}</span>')
            if parts:
                prefix_jsx = " <> " + " ".join(parts) + " </> "
            # Build formatter
            if fmt_type == "currency":
                formatter = '(val:any) => formatCurrency(val as number, "'+currency+'")'
            elif fmt_type == "percent":
                formatter = '(val:any) => (val!=null ? `${(Number(val)*100).toFixed(2)}%` : "")'
            else:
                formatter = None
            lines.append("          <Card>")
            stat_line = '            <Statistic title="'+title+'" value={'+str(value)+'}'
            if formatter:
                stat_line += ' formatter={' + formatter + '}'
            if prefix_jsx.strip():
                stat_line += ' prefix={' + prefix_jsx + '}'
            if suffix:
                stat_line += ' suffix={"'+suffix+'"}'
            stat_line += ' />'
            lines.append(stat_line)
            lines.append("          </Card>")

        elif t == "chart":
            cid = w["id"]
            title = w.get("title","Chart")
            ctype = w.get("chart","line")
            lines += [
                "          <Card>",
                f'            <Title level={{4}}>{title}</Title>',
                f'            <ReactApexChart options={{options_{cid}}} series={{series_{cid}}} type="{ctype}" height={{300}} />',
                "          </Card>"
            ]

        elif t == "table":
            cid = w["id"]
            title = w.get("title","Table")
            page_size = (w.get("pagination") or {}).get("pageSize", 10)
            lines += [
                "          <Card>",
                f'            <Title level={{4}}>{title}</Title>',
                f'            <Table columns={{columns_{cid}}} dataSource={{data_{cid}}} pagination={{{{ pageSize: {page_size} }}}} rowKey="key" />',
                "          </Card>"
            ]

        elif t == "text":
            title = w.get("title","Text")
            value = w.get("value","")
            lines += [
                "          <Card>",
                f'            <Title level={{4}}>{title}</Title>',
                f'            <Paragraph>{value}</Paragraph>',
                "          </Card>"
            ]

        else:
            lines += ['          <Card>Unsupported widget type: '+str(t)+'</Card>']

        lines.append("        </Col>")

    # close
    lines += ["      </Row>", "    </div>", "  );", "};", "", "export default Dashboard;", ""]
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="input_path", required=True)
    ap.add_argument("--out", dest="output_path", default="dashboard.tsx")
    args = ap.parse_args()

    schema = json.loads(Path(args.input_path).read_text())
    tsx = build_component(schema)
    Path(args.output_path).write_text(tsx)

if __name__ == "__main__":
    main()
