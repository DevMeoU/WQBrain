#!/bin/bash

# Script hướng dẫn chạy AlphaGenerator
chcp 65001

function show_menu {
    clear
    echo "==================================="
    echo "   HUONG DAN CHAY ALPHAGENERATOR"
    echo "==================================="
    echo ""
    echo "  1. Kiem tra moi truong va bien moi truong"
    echo "  2. Chay watchdog (tu dong hoa toan bo: git pull, PDF, chien luoc, mo phong)"
    echo "  3. Chay xu ly PDF nghien cuu (yeu cau API keys)"
    echo "  4. Chay xu ly chien luoc giao dich (yeu cau API keys)"
    echo "  5. Chay gui den mo phong"
    echo "  6. Chay kiem tra cai tien (logging, retry, cache, etc.)"
    echo "  7. Chay vi du xu ly cai tien"
    echo "  8. Kiem tra ket noi API (Groq, DeepInfra, OpenRouter)"
    echo "  9. Xem huong dan chi tiet"
    echo "  0. Thoat"
    echo ""
    echo "==================================="
    echo ""
}

function run_command {
    clear
    echo "Dang chay $1..."
    python run_guide.py $2
    echo ""
    echo "Nhan Enter de quay lai menu..."
    read
}

while true; do
    show_menu
    read -p "Nhap lua chon cua ban: " choice
    
    case $choice in
        1)
            run_command "kiem tra moi truong" "check"
            ;;
        2)
            run_command "watchdog (tu dong hoa toan bo quy trinh)" "watchdog"
            ;;
        3)
            run_command "xu ly PDF nghien cuu" "research"
            ;;
        4)
            run_command "xu ly chien luoc giao dich" "strategies"
            ;;
        5)
            run_command "gui den mo phong" "simulation"
            ;;
        6)
            run_command "kiem tra cai tien" "test"
            ;;
        7)
            run_command "vi du xu ly cai tien" "example"
            ;;
        8)
            run_command "kiem tra ket noi API" "connection"
            ;;
        9)
            run_command "huong dan" "help"
            ;;
        0)
            echo "Cam on ban da su dung AlphaGenerator!"
            sleep 2
            exit 0
            ;;
        *)
            echo "Lua chon khong hop le. Vui long thu lai."
            sleep 2
            ;;
    esac
done