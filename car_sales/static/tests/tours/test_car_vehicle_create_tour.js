/** @odoo-module **/

import { registry } from "@web/core/registry";

/**
 * Tour: 建立新車輛（國產新車）
 * Feature: 車輛庫存管理 — Rule: 倉庫人員可直接上架車輛
 * When: 建立車輛，填寫 VIN / 品牌 / 型號 / 年份 / 顏色 / 成本 / 建議售價
 * Then: 車輛出現在庫存列表
 */
registry.category("web_tour.tours").add("test_car_vehicle_create_tour", {
    url: "/odoo/action-car_sales.car_sales_car_vehicle_action",
    test: true,
    steps: () => [
        // ── 導航：確認列表已載入 ──
        {
            content: "確認車輛庫存列表已載入",
            trigger: ".o_list_view",
        },
        // ── When: 點擊新增 ──
        {
            content: "點擊新增按鈕",
            trigger: ".o_list_button_add",
            run: "click",
        },
        // 確認表單載入
        {
            content: "確認車輛表單已載入（可編輯）",
            trigger: ".o_form_view",
        },
        // ── When: 填寫 datatable 每一個欄位 ──
        // 欄位 1: vin (Char, required)
        {
            content: "填寫 VIN",
            trigger: ".o_field_widget[name='vin'] input",
            run: "edit TOUR001234567",
        },
        // 欄位 2: brand (Char, required)
        {
            content: "填寫品牌",
            trigger: ".o_field_widget[name='brand'] input",
            run: "edit Toyota",
        },
        // 欄位 3: model (Char, required)
        {
            content: "填寫型號",
            trigger: ".o_field_widget[name='model'] input",
            run: "edit Camry 2.5",
        },
        // 欄位 4: year (Integer, required)
        {
            content: "填寫年份",
            trigger: ".o_field_widget[name='year'] input",
            run: "edit 2025",
        },
        // 欄位 5: color (Char)
        {
            content: "填寫顏色",
            trigger: ".o_field_widget[name='color'] input",
            run: "edit 白",
        },
        // 欄位 6: cost (Monetary, required) — vehicle_type=new, source=domestic 為預設值
        {
            content: "填寫成本",
            trigger: ".o_field_widget[name='cost'] input",
            run: "edit 850000",
        },
        // 欄位 7: list_price (Monetary)
        {
            content: "填寫建議售價",
            trigger: ".o_field_widget[name='list_price'] input",
            run: "edit 980000",
        },
        // ── 儲存：返回列表觸發 autosave ──
        {
            content: "返回列表（觸發自動儲存）",
            trigger: ".o_back_button, .breadcrumb-item:first-child a",
            run: "click",
        },
        // ── Then: 驗證操作成功 + 記錄出現在列表 ──
        {
            content: "確認車輛列表已載入",
            trigger: ".o_list_view",
        },
        {
            content: "確認新車輛 VIN TOUR001234567 出現在列表中",
            trigger: ".o_list_view .o_data_row td:contains('TOUR001234567')",
        },
    ],
});
