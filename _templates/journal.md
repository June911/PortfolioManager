---
type: daily
date: {{date:YYYY-MM-DD}}
tags: []
---

## {{date:YYYY-MM-DD}} {{date:dddd}}

## 事件

```dataviewjs
const events = await dv.io.csv("6-data/events.csv")
const today = dv.date("today")
const nextWeek = dv.date("today").plus({days: 14})
const upcoming = events.filter(e => {
  const d = dv.date(e.date)
  return d >= today && d <= nextWeek
})
if (upcoming.length > 0) {
  dv.table(["日期", "事件", "类型"],
    upcoming.map(e => [dv.date(e.date).toFormat("MM-dd"), e.event, e.type]))
} else {
  dv.paragraph("本周无事件")
}
```

## 待处理

```tasks
not done
path includes 0-journal/2026
path does not include {{date:MM-DD}}
```

## Todo

work

research

portfolio

## 思考

## 交易

## 机会
<!-- 标的：类型，信号，决策（理由） -->

## 记录
<!-- #ai #crypto #stock #macro #thought -->
