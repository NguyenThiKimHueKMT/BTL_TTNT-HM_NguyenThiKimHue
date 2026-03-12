const boardDiv = document.getElementById("chessboard");

// ================= BÀN CỜ =================
let board = [
  ["br","bn","bb","bq","bk","bb","bn","br"],
  ["bp","bp","bp","bp","bp","bp","bp","bp"],
  ["","","","","","","",""],
  ["","","","","","","",""],
  ["","","","","","","",""],
  ["","","","","","","",""],
  ["wp","wp","wp","wp","wp","wp","wp","wp"],
  ["wr","wn","wb","wq","wk","wb","wn","wr"]
];

let selected = null;
let currentTurn = "w"; // w = trắng, b = đen

// ================= VẼ BÀN CỜ =================
function drawBoard() {
    boardDiv.innerHTML = "";

    for (let r = 0; r < 8; r++) {
        for (let c = 0; c < 8; c++) {
            const sq = document.createElement("div");
            sq.className = "square " + ((r + c) % 2 === 0 ? "light" : "dark");

            if (selected && selected.r === r && selected.c === c) {
                sq.classList.add("selected");
            }

            sq.onclick = () => onSquareClick(r, c);

            if (board[r][c] !== "") {
                const img = document.createElement("img");
                img.src = `hinhanh/${board[r][c]}.png`;
                img.draggable = false;
                sq.appendChild(img);
            }

            boardDiv.appendChild(sq);
        }
    }
}

// ================= CLICK Ô CỜ =================
function onSquareClick(r, c) {
    if (!selected) {
        // Chỉ được chọn quân đúng lượt
        if (board[r][c] !== "" && board[r][c][0] === currentTurn) {
            selected = { r, c };
        }
    } else {
        if (tryMove(selected.r, selected.c, r, c)) {
            // Đổi lượt sau khi đi hợp lệ
            currentTurn = currentTurn === "w" ? "b" : "w";
        }
        selected = null;
    }
    drawBoard();
}

// ================= THỬ ĐI QUÂN =================
function tryMove(fr, fc, tr, tc) {
    const piece = board[fr][fc];
    if (!piece) return false;

    if (isValidMove(piece, fr, fc, tr, tc)) {
        board[tr][tc] = piece;
        board[fr][fc] = "";
        return true;
    }
    return false;
}

// ================= KIỂM TRA LUẬT =================
function isValidMove(piece, fr, fc, tr, tc) {
    if (tr < 0 || tr > 7 || tc < 0 || tc > 7) return false;

    const target = board[tr][tc];
    if (target !== "" && target[0] === piece[0]) return false;

    const dr = tr - fr;
    const dc = tc - fc;

    switch (piece[1]) {
        case "p": return pawnMove(piece, fr, fc, tr, tc);
        case "r": return rookMove(fr, fc, tr, tc);
        case "n": return knightMove(dr, dc);
        case "b": return bishopMove(fr, fc, tr, tc);
        case "q": return queenMove(fr, fc, tr, tc);
        case "k": return kingMove(dr, dc);
    }
    return false;
}

// ================= LUẬT CÁC QUÂN =================
function pawnMove(piece, fr, fc, tr, tc) {
    const dir = piece[0] === "w" ? -1 : 1;

    // Đi thẳng
    if (fc === tc && board[tr][tc] === "" && tr === fr + dir)
        return true;

    // Ăn chéo
    if (Math.abs(tc - fc) === 1 &&
        tr === fr + dir &&
        board[tr][tc] !== "" &&
        board[tr][tc][0] !== piece[0])
        return true;

    return false;
}

function rookMove(fr, fc, tr, tc) {
    if (fr !== tr && fc !== tc) return false;
    return clearPath(fr, fc, tr, tc);
}

function bishopMove(fr, fc, tr, tc) {
    if (Math.abs(fr - tr) !== Math.abs(fc - tc)) return false;
    return clearPath(fr, fc, tr, tc);
}

function queenMove(fr, fc, tr, tc) {
    return rookMove(fr, fc, tr, tc) || bishopMove(fr, fc, tr, tc);
}

function knightMove(dr, dc) {
    return (Math.abs(dr) === 2 && Math.abs(dc) === 1) ||
           (Math.abs(dr) === 1 && Math.abs(dc) === 2);
}

function kingMove(dr, dc) {
    return Math.abs(dr) <= 1 && Math.abs(dc) <= 1;
}

function clearPath(fr, fc, tr, tc) {
    const stepR = Math.sign(tr - fr);
    const stepC = Math.sign(tc - fc);

    let r = fr + stepR;
    let c = fc + stepC;

    while (r !== tr || c !== tc) {
        if (board[r][c] !== "") return false;
        r += stepR;
        c += stepC;
    }
    return true;
}

// ================= NÚT =================
document.getElementById("restart").onclick = () => location.reload();
document.getElementById("exit").onclick = () => alert("Thoát game!");

drawBoard();
