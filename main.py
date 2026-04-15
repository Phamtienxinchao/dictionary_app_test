import tkinter as tk
from tkinter import ttk, messagebox

# ==========================================
# CẤU TRÚC DỮ LIỆU: RADIX-TRIE NODE & ENGINE
# ==========================================
class RadixNode:
    def __init__(self, meaning=None):
        # Dictionary lưu các cạnh rẽ nhánh: { "chuỗi_ký_tự" : RadixNode }
        self.children = {}
        self.meaning = meaning

class RadixTrie:
    def __init__(self):
        self.root = RadixNode()

    def insert(self, word, meaning):
        node = self.root
        while word:
            match_edge = None
            match_len = 0
            
            # Tìm cạnh có chung tiền tố dài nhất với từ cần thêm
            for edge in node.children:
                l = 0
                while l < len(word) and l < len(edge) and word[l] == edge[l]:
                    l += 1
                if l > 0:
                    match_edge = edge
                    match_len = l
                    break

            # Trường hợp 1: Không có tiền tố chung -> Tạo nhánh mới hoàn toàn
            if match_len == 0:
                node.children[word] = RadixNode(meaning)
                return

            # Trường hợp 2: Khớp hoàn toàn với cạnh hiện tại -> Đi tiếp xuống dưới
            if match_len == len(match_edge):
                word = word[match_len:]
                node = node.children[match_edge]
                if not word: # Nếu đã hết chữ -> Cập nhật nghĩa tại nút này
                    node.meaning = meaning
                    return
            # Trường hợp 3: Khớp một phần -> TÁCH NÚT (Split)
            else:
                common_prefix = match_edge[:match_len]
                remaining_edge = match_edge[match_len:]
                remaining_word = word[match_len:]

                # Lấy nút con cũ ra
                child_node = node.children.pop(match_edge)

                # Tạo nút trung gian mới
                new_node = RadixNode()
                new_node.children[remaining_edge] = child_node
                node.children[common_prefix] = new_node

                # Thêm phần còn lại của từ mới (nếu có)
                if remaining_word:
                    new_node.children[remaining_word] = RadixNode(meaning)
                else:
                    new_node.meaning = meaning
                return

    def search(self, word):
        node = self.root
        while word:
            match_edge = None
            for edge in node.children:
                if word.startswith(edge):
                    match_edge = edge
                    break
            if not match_edge:
                return None
            
            word = word[len(match_edge):]
            node = node.children[match_edge]

        return node.meaning if not word else None

    def delete(self, word):
        return self._delete_helper(self.root, word)

    def _delete_helper(self, node, word):
        if not word:
            if node.meaning is not None:
                node.meaning = None # Xóa nghĩa
            return len(node.children) == 0

        match_edge = None
        for edge in node.children:
            if word.startswith(edge):
                match_edge = edge
                break

        if not match_edge:
            return False # Không tìm thấy từ

        remaining_word = word[len(match_edge):]
        child_node = node.children[match_edge]

        should_delete_child = self._delete_helper(child_node, remaining_word)

        # Xóa nhánh nếu nó trống
        if should_delete_child:
            del node.children[match_edge]
        # GỘP NÚT (Compact/Merge) nếu nút hiện tại mất nghĩa và chỉ còn đúng 1 con
        elif len(child_node.children) == 1 and child_node.meaning is None:
            only_edge, grandchild = list(child_node.children.items())[0]
            del node.children[match_edge]
            new_edge = match_edge + only_edge
            node.children[new_edge] = grandchild

        return len(node.children) == 0 and node.meaning is None

# ==========================================
# GIAO DIỆN NGƯỜI DÙNG (GUI) 
# ==========================================
class DictionaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Từ Điển Tiếng Anh - Radix Trie (CS523.Q21)")
        self.root.geometry("1000x600")
        self.trie = RadixTrie()

        self.setup_ui()
        self.load_sample_data()

    def setup_ui(self):
        # --- Khung bên trái: Thao tác ---
        left_frame = tk.Frame(self.root, width=350, bg="#f0f0f0", padx=20, pady=20)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(left_frame, text="QUẢN LÝ TỪ ĐIỂN", font=("Arial", 16, "bold"), bg="#f0f0f0").pack(pady=10)

        tk.Label(left_frame, text="Từ tiếng Anh (Word):", bg="#f0f0f0").pack(anchor="w", pady=(10,0))
        self.entry_word = tk.Entry(left_frame, font=("Arial", 12), width=30)
        self.entry_word.pack(pady=5)

        tk.Label(left_frame, text="Nghĩa tiếng Việt (Meaning):", bg="#f0f0f0").pack(anchor="w", pady=(10,0))
        self.entry_meaning = tk.Entry(left_frame, font=("Arial", 12), width=30)
        self.entry_meaning.pack(pady=5)

        # Buttons
        btn_frame = tk.Frame(left_frame, bg="#f0f0f0")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Thêm Từ", bg="#4CAF50", fg="white", width=12, command=self.handle_insert).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Tìm Nghĩa", bg="#2196F3", fg="white", width=12, command=self.handle_search).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="Xóa Từ", bg="#f44336", fg="white", width=12, command=self.handle_delete).grid(row=1, column=0, columnspan=2, pady=5, sticky="we")

        self.lbl_result = tk.Label(left_frame, text="", font=("Arial", 12, "italic"), bg="#f0f0f0", fg="#333", wraplength=300, justify="left")
        self.lbl_result.pack(pady=20)

        # --- Khung bên phải: Trực quan hóa Radix Trie ---
        right_frame = tk.Frame(self.root, padx=10, pady=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_frame, text="MÔ HÌNH DỮ LIỆU RADIX-TRIE", font=("Arial", 14, "bold")).pack(pady=5)

        # Dùng Treeview để vẽ cây rẽ nhánh
        self.tree_ui = ttk.Treeview(right_frame, columns=("Meaning",))
        self.tree_ui.heading("#0", text="Tiền tố (Edge)")
        self.tree_ui.heading("Meaning", text="Nghĩa (nếu là từ hoàn chỉnh)")
        self.tree_ui.column("#0", width=250, stretch=tk.NO)
        self.tree_ui.column("Meaning", width=250)
        self.tree_ui.pack(fill=tk.BOTH, expand=True)

    def load_sample_data(self):
        # 40 từ vựng được gom nhóm theo tiền tố để test thuật toán Radix-Trie
        samples = [
            # Nhóm 1: Tiền tố 'app'
            ("app", "ứng dụng (viết tắt)"),
            ("apple", "quả táo"),
            ("apply", "áp dụng / nộp đơn"),
            ("application", "đơn xin / ứng dụng"),
            ("appreciate", "đánh giá cao"),
            ("approach", "tiếp cận"),
            
            # Nhóm 2: Tiền tố 'bat'
            ("bat", "con dơi / gậy bóng chày"),
            ("bath", "bồn tắm"),
            ("bathe", "tắm rửa"),
            ("battery", "cục pin"),
            ("battle", "trận chiến"),
            
            # Nhóm 3: Tiền tố 'car' & 'cat'
            ("car", "ô tô"),
            ("card", "thẻ"),
            ("care", "chăm sóc"),
            ("career", "sự nghiệp"),
            ("carpet", "tấm thảm"),
            ("carrot", "cà rốt"),
            ("cart", "xe đẩy hàng"),
            ("cat", "con mèo"),
            
            # Nhóm 4: Tiền tố 'com'
            ("com", "tên miền thương mại"),
            ("common", "chung / phổ biến"),
            ("company", "công ty"),
            ("compare", "so sánh"),
            ("complete", "hoàn thành"),
            ("compute", "tính toán"),
            ("computer", "máy vi tính"),
            
            # Nhóm 5: Tiền tố 'inter'
            ("inter", "ở giữa / liên kết"),
            ("interact", "tương tác"),
            ("interest", "sự quan tâm / sở thích"),
            ("international", "quốc tế"),
            ("internet", "mạng internet"),
            ("interview", "cuộc phỏng vấn"),
            
            # Nhóm 6: Tiền tố 'pro'
            ("pro", "chuyên nghiệp (viết tắt)"),
            ("process", "quá trình"),
            ("produce", "sản xuất"),
            ("product", "sản phẩm"),
            ("program", "chương trình"),
            ("programmer", "lập trình viên"),
            ("project", "dự án"),
            
            # Nhóm 7: Các từ lẻ để test rẽ nhánh gốc
            ("sun", "mặt trời"),
            ("sunflower", "hoa hướng dương")
        ]
        
        for w, m in samples:
            self.trie.insert(w, m)
            
        self.refresh_tree_ui()

    def handle_insert(self):
        word = self.entry_word.get().strip().lower()
        meaning = self.entry_meaning.get().strip()
        if not word or not meaning:
            messagebox.showwarning("Lỗi", "Vui lòng nhập cả từ và nghĩa!")
            return
        
        self.trie.insert(word, meaning)
        self.lbl_result.config(text=f"Đã thêm: {word} -> {meaning}", fg="green")
        self.refresh_tree_ui()
        self.entry_word.delete(0, tk.END)
        self.entry_meaning.delete(0, tk.END)

    def handle_search(self):
        word = self.entry_word.get().strip().lower()
        if not word:
            return
        meaning = self.trie.search(word)
        if meaning:
            self.lbl_result.config(text=f"Kết quả tra cứu:\n{word}: {meaning}", fg="blue")
        else:
            self.lbl_result.config(text=f"Không tìm thấy từ '{word}' trong từ điển.", fg="red")

    def handle_delete(self):
        word = self.entry_word.get().strip().lower()
        if not word:
            return
        
        if self.trie.search(word):
            self.trie.delete(word)
            self.lbl_result.config(text=f"Đã xóa thành công từ: {word}", fg="green")
            self.refresh_tree_ui()
            self.entry_word.delete(0, tk.END)
        else:
            self.lbl_result.config(text=f"Từ '{word}' không tồn tại để xóa.", fg="red")

    def refresh_tree_ui(self):
        # Xóa sạch cây cũ trên giao diện
        for item in self.tree_ui.get_children():
            self.tree_ui.delete(item)
        # Vẽ lại từ gốc
        self._draw_node("", self.trie.root)

    def _draw_node(self, parent_id, node):
        for edge_str, child_node in node.children.items():
            display_text = f"─ {edge_str}"
            meaning_text = f"[{child_node.meaning}]" if child_node.meaning else ""
            
            # Chèn nhánh vào UI
            item_id = self.tree_ui.insert(parent_id, "end", text=display_text, values=(meaning_text,), open=True)
            # Đệ quy vẽ tiếp các nhánh con
            self._draw_node(item_id, child_node)

if __name__ == "__main__":
    root = tk.Tk()
    app = DictionaryApp(root)
    root.mainloop()