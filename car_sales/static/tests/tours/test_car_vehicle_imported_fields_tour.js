/** @odoo-module **/

import { registry } from "@web/core/registry";

/**
 * Tour: 進口車欄位顯示驗證
 * Feature: 車輛庫存管理 — Rule: 進口車需記錄到貨日期與完稅成本
 * When: 車輛來源設為「進口」
 * Then: 系統應顯示「原產地」「到貨日期」「完稅總成本」欄位
 * And: 完稅總成本由使用者手動填入（不自動計算）
 */
registry.category("web_tour.tours").add("test_car_vehicle_imported_fields_tour", {
    url: "/odoo/action-car_sales.car_sales_car_vehicle_action",
    test: true,
    steps: () => [
        // ── 導航：確認列表已載入 ──
        {
            content: "確認車輛庫存列表已載入",
            trigger: ".o_list_view",
        },
        // ── When: 建立新車輛 ──
        {
            content: "點擊新增按鈕",
            trigger: ".o_list_button_add",
            run: "click",
        },
        {
            content: "確認車輛表單已載入",
            trigger: ".o_form_view",
        },
        // 填寫必填欄位
        {
            content: "填寫 VIN（進口車）",
            trigger: ".o_field_widget[name='vin'] input",
            run: "edit IMPORT001234",
        },
        {
            content: "填寫品牌",
            trigger: ".o_field_widget[name='brand'] input",
            run: "edit BMW",
        },
        {
            content: "填寫型號",
            trigger: ".o_field_widget[name='model'] input",
            run: "edit 520i",
        },
        {
            content: "填寫年份",
            trigger: ".o_field_widget[name='year'] input",
            run: "edit 2025",
        },
        // ── When: 設定車輛來源為「進口」（Odoo 19 SelectMenu 元件，非 native select）──
        // Step 1: 點擊 SelectMenu toggler 展開下拉選單
        {
            content: "開啟車輛來源下拉選單",
            trigger: ".o_field_widget[name='source'] .o_select_menu_toggler",
            run: "click",
        },
        // Step 2: 點擊「進口」選項
        {
            content: "選擇進口",
            trigger: ".o_field_selection_menu .o_select_menu_item:contains('進口')",
            run: "click",
        },
        // ── Then: 驗證進口車欄位已顯示（直接嘗試填寫驗證可存取性）──
        {
            content: "填寫原產地",
            trigger: ".o_field_widget[name='origin_country'] input",
            run: "edit 德國",
        },
        {
            content: "填寫到貨日期",
            trigger: ".o_field_widget[name='arrival_date'] input",
            run: "edit 2026-01-15",
        },
        {
            content: "填寫完稅總成本（手動填入）",
            trigger: ".o_field_widget[name='customs_cost'] input",
            run: "edit 2100000",
        },
        // 填寫其他必填欄位
        {
            content: "填寫成本",
            trigger: ".o_field_widget[name='cost'] input",
            run: "edit 1800000",
        },
        {
            content: "填寫建議售價",
            trigger: ".o_field_widget[name='list_price'] input",
            run: "edit 2200000",
        },
        // ── 儲存並驗證 ──
        {
            content: "返回列表（觸發自動儲存）",
            trigger: ".o_back_button, .breadcrumb-item:first-child a",
            run: "click",
        },
        {
            content: "確認車輛列表已載入",
            trigger: ".o_list_view",
        },
        {
            content: "確認進口車 BMW 520i 出現在列表中",
            trigger: ".o_list_view .o_data_row td:contains('IMPORT001234')",
        },
    ],
});
