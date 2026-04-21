/** @odoo-module **/

import { registry } from "@web/core/registry";

/**
 * Tour: 業務員業績統計列表查看
 * Feature: 業績統計 — Rule: 系統統計業務員月度銷售台數、金額與毛利
 * When: 業務員查詢月度業績
 * Then: 系統應顯示銷售台數、銷售金額、毛利金額
 * And: 顯示台數達成率、金額達成率
 * And: 顯示年度預估銷售額
 */
registry.category("web_tour.tours").add("test_car_salesperson_performance_list_tour", {
    url: "/odoo/action-car_sales.car_sales_car_salesperson_performance_action",
    test: true,
    steps: () => [
        // ── Then: 確認業績列表已載入 ──
        {
            content: "確認業務員業績列表已載入",
            trigger: ".o_list_view",
        },
        // ── Then: 驗證業績資料列存在 ──
        {
            content: "確認業績資料列已出現",
            trigger: ".o_list_view .o_data_row",
        },
        // ── Then: 驗證關鍵欄位存在（銷售台數、金額達成率）──
        {
            content: "確認銷售台數欄位存在",
            trigger: ".o_list_view .o_data_row td[name='units_sold']",
        },
        {
            content: "確認台數達成率欄位存在",
            trigger: ".o_list_view .o_data_row td[name='achievement_rate_units']",
        },
        {
            content: "確認年度預估銷售額欄位存在",
            trigger: ".o_list_view .o_data_row td[name='annual_forecast']",
        },
    ],
});
