# React Dashboard Generator

A Python tool that generates React TypeScript dashboard components from JSON schema configurations. Create beautiful, responsive dashboards with various widget types including KPIs, charts, tables, and text blocks.

## Features

- 🎨 **Multiple Widget Types**: KPI cards, charts, tables, and text blocks
- 📊 **Chart Support**: Bar, line, area, donut, pie, and radar charts using ApexCharts
- 💰 **Currency Formatting**: Built-in support for multiple currencies (IDR, USD, etc.)
- 📱 **Responsive Layout**: Bootstrap-style responsive grid system
- 🎯 **TypeScript Ready**: Generates type-safe TypeScript React components
- 🚀 **Ant Design Integration**: Uses Ant Design components for consistent UI

## Installation

Clone the repository:
```bash
git clone https://github.com/kikiginanjar16/react-dashboard-generator.git
cd react-dashboard-generator
```

## Usage

Generate a dashboard component from a JSON schema:

```bash
python main.py --in schema.json --out dashboard.tsx
```

### Parameters

- `--in`: Path to input JSON schema file (required)
- `--out`: Output path for generated TypeScript file (default: `dashboard.tsx`)

## Schema Structure

### Basic Schema Format

```json
{
  "layout": {
    "container": {
      "maxWidth": 1200
    },
    "row": {
      "gutter": [16, 16],
      "wrap": true,
      "justify": "start",
      "align": "top"
    },
    "defaultCol": {
      "xs": 24,
      "md": 12,
      "lg": 8
    }
  },
  "widgets": [
    // Widget definitions here
  ]
}
```

### Widget Types

#### 1. KPI Widget

Display key performance indicators with formatting options:

```json
{
  "id": "revenue_kpi",
  "type": "kpi",
  "title": "Monthly Revenue",
  "value": 150000000,
  "format": {
    "type": "currency",
    "currency": "IDR"
  },
  "prefix": "Rp",
  "suffix": "/month",
  "icon": "💹",
  "col": {
    "xs": 24,
    "md": 8
  }
}
```

**KPI Options:**
- `format.type`: `"currency"`, `"number"`, or `"percent"`
- `format.currency`: Currency code (e.g., `"IDR"`, `"USD"`)
- `prefix`: Text/symbol before the value
- `suffix`: Text after the value
- `icon`: Emoji or icon to display

#### 2. Chart Widget

Create various chart types using ApexCharts:

```json
{
  "id": "sales_chart",
  "type": "chart",
  "title": "Sales Trend",
  "chart": "line",
  "series": [
    {
      "name": "Sales",
      "data": [30, 40, 35, 50, 49, 60, 70]
    }
  ],
  "categories": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"],
  "options": {
    "colors": ["#1890ff"]
  },
  "col": {
    "xs": 24,
    "md": 16
  }
}
```

**Supported Chart Types:**
- `bar`: Vertical bar chart
- `line`: Line chart with smooth curves
- `area`: Area chart with smooth curves
- `donut`: Donut chart
- `pie`: Pie chart
- `radar`: Radar/spider chart

#### 3. Table Widget

Display tabular data with formatting:

```json
{
  "id": "products_table",
  "type": "table",
  "title": "Product Performance",
  "columns": [
    {
      "title": "Product",
      "dataIndex": "product",
      "key": "product"
    },
    {
      "title": "Revenue",
      "dataIndex": "revenue",
      "key": "revenue",
      "type": "currency",
      "currency": "IDR"
    },
    {
      "title": "Growth",
      "dataIndex": "growth",
      "key": "growth",
      "type": "percent"
    }
  ],
  "data": [
    {
      "key": "1",
      "product": "Product A",
      "revenue": 5000000,
      "growth": 0.15
    }
  ],
  "pagination": {
    "pageSize": 10
  },
  "col": {
    "xs": 24
  }
}
```

**Column Types:**
- `currency`: Formats numbers as currency
- `date`: Formats dates using Indonesian locale
- `percent`: Converts decimals to percentages
- `number`: Formats numbers with thousand separators

#### 4. Text Widget

Display formatted text content:

```json
{
  "id": "description",
  "type": "text",
  "title": "Dashboard Overview",
  "value": "This dashboard shows key metrics for our business performance.",
  "col": {
    "xs": 24
  }
}
```

### Layout Configuration

#### Container Options
- `maxWidth`: Maximum width of the dashboard container (default: 1200)

#### Row Options
- `gutter`: Spacing between columns `[horizontal, vertical]` (default: `[16, 16]`)
- `wrap`: Whether columns should wrap to new lines (default: `true`)
- `justify`: Horizontal alignment (`"start"`, `"center"`, `"end"`, `"space-around"`, `"space-between"`)
- `align`: Vertical alignment (`"top"`, `"middle"`, `"bottom"`)

#### Column Responsive Breakpoints
- `xs`: Extra small devices (< 576px)
- `sm`: Small devices (≥ 576px)
- `md`: Medium devices (≥ 768px)
- `lg`: Large devices (≥ 992px)
- `xl`: Extra large devices (≥ 1200px)
- `order`: Display order of the column

## Generated Component

The tool generates a complete React TypeScript component with:

- **Imports**: React, ApexCharts, and Ant Design components
- **Helper Functions**: Currency and date formatting utilities
- **Type Safety**: TypeScript interfaces and type annotations
- **Responsive Layout**: Bootstrap-style grid system
- **Accessibility**: Proper ARIA labels and semantic HTML

### Example Output Structure

```typescript
import React from "react";
import ReactApexChart from "react-apexcharts";
import { Row, Col, Card, Typography, Table, Statistic } from "antd";

const Dashboard: React.FC = () => {
  return (
    <div style={{ maxWidth: 1200, margin: "0 auto", padding: 16 }}>
      <Row gutter={[16, 16]} wrap={true} justify="start" align="top">
        {/* Generated widgets */}
      </Row>
    </div>
  );
};

export default Dashboard;
```

## Prerequisites for Generated Component

Make sure your React project has these dependencies installed:

```bash
npm install antd react-apexcharts apexcharts
# or
yarn add antd react-apexcharts apexcharts
```

## Example Schema Files

### Simple KPI Dashboard
```json
{
  "layout": {
    "container": { "maxWidth": 1200 },
    "row": { "gutter": [16, 16] },
    "defaultCol": { "xs": 24, "md": 8 }
  },
  "widgets": [
    {
      "id": "revenue",
      "type": "kpi",
      "title": "Total Revenue",
      "value": 250000000,
      "format": { "type": "currency", "currency": "IDR" },
      "icon": "💰"
    },
    {
      "id": "users",
      "type": "kpi",
      "title": "Active Users",
      "value": 1250,
      "format": { "type": "number" },
      "icon": "👥"
    },
    {
      "id": "conversion",
      "type": "kpi",
      "title": "Conversion Rate",
      "value": 0.034,
      "format": { "type": "percent" },
      "icon": "📈"
    }
  ]
}
```

### Mixed Widget Dashboard
```json
{
  "layout": {
    "container": { "maxWidth": 1400 },
    "row": { "gutter": [20, 20] }
  },
  "widgets": [
    {
      "id": "monthly_sales",
      "type": "chart",
      "title": "Monthly Sales",
      "chart": "bar",
      "series": [{"name": "Sales", "data": [120, 132, 101, 134, 90, 230, 210]}],
      "categories": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"],
      "col": { "xs": 24, "lg": 12 }
    },
    {
      "id": "top_products",
      "type": "table",
      "title": "Top Products",
      "columns": [
        {"title": "Product", "dataIndex": "name"},
        {"title": "Sales", "dataIndex": "sales", "type": "currency", "currency": "IDR"}
      ],
      "data": [
        {"key": "1", "name": "Product A", "sales": 15000000},
        {"key": "2", "name": "Product B", "sales": 12000000}
      ],
      "col": { "xs": 24, "lg": 12 }
    }
  ]
}
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Kiki Ginanjar** - [GitHub](https://github.com/kikiginanjar16)

---

Made with ❤️ for creating beautiful React dashboards