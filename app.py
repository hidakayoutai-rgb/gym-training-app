import sqlite3
from datetime import date

import streamlit as st


# --------------------------------
# ページ設定
# --------------------------------
st.set_page_config(
    page_title="筋トレ記録アプリ",
    page_icon="🏋️",
    layout="centered"
)

st.title("🏋️ 筋トレ記録アプリ")
st.write(
    "各セットの重量と回数を記録し、"
    "同じ種目の前回記録を確認できます。"
)


# --------------------------------
# データベース
# --------------------------------
def get_connection():
    return sqlite3.connect("training.db")


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS training_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            training_date TEXT NOT NULL,
            body_part TEXT NOT NULL,
            exercise TEXT NOT NULL,
            training_weight REAL NOT NULL,
            set_count INTEGER NOT NULL,
            reps TEXT NOT NULL,
            minutes INTEGER NOT NULL,
            intensity TEXT NOT NULL,
            calories REAL NOT NULL,
            set_weights TEXT
        )
        """
    )

    # 以前作ったデータベースにset_weights列がない場合は追加
    cursor.execute("PRAGMA table_info(training_records)")
    columns = [column[1] for column in cursor.fetchall()]

    if "set_weights" not in columns:
        cursor.execute(
            "ALTER TABLE training_records ADD COLUMN set_weights TEXT"
        )

    conn.commit()
    conn.close()


def save_record(
    training_date,
    body_part,
    exercise,
    set_weights,
    reps,
    minutes,
    intensity,
    calories
):
    conn = get_connection()
    cursor = conn.cursor()

    set_count = len(reps)

    # 以前のデータ形式との互換性のため、
    # 1セット目の重量もtraining_weightに保存
    first_weight = set_weights[0] if set_weights else 0.0

    cursor.execute(
        """
        INSERT INTO training_records (
            training_date,
            body_part,
            exercise,
            training_weight,
            set_count,
            reps,
            minutes,
            intensity,
            calories,
            set_weights
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            str(training_date),
            body_part,
            exercise,
            first_weight,
            set_count,
            ",".join(map(str, reps)),
            minutes,
            intensity,
            calories,
            ",".join(map(str, set_weights))
        )
    )

    conn.commit()
    conn.close()


def get_last_record(exercise):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            training_date,
            training_weight,
            set_count,
            reps,
            minutes,
            intensity,
            calories,
            set_weights
        FROM training_records
        WHERE exercise = ?
        ORDER BY training_date DESC, id DESC
        LIMIT 1
        """,
        (exercise,)
    )

    record = cursor.fetchone()
    conn.close()

    return record


def get_all_records():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            training_date,
            body_part,
            exercise,
            training_weight,
            set_count,
            reps,
            minutes,
            calories,
            set_weights
        FROM training_records
        ORDER BY training_date DESC, id DESC
        """
    )

    records = cursor.fetchall()
    conn.close()

    return records


create_table()


# --------------------------------
# 種目一覧
# --------------------------------
exercise_list = {
    "胸": [
        "ベンチプレス",
        "インクラインベンチプレス",
        "デクラインベンチプレス",
        "ダンベルプレス",
        "インクラインダンベルプレス",
        "チェストプレス",
        "ダンベルフライ",
        "ペックフライ",
        "ケーブルクロスオーバー",
        "腕立て伏せ",
        "ディップス"
    ],

    "背中": [
        "ラットプルダウン",
        "懸垂",
        "シーテッドロー",
        "ワンハンドダンベルロー",
        "ベントオーバーロー",
        "Tバーロー",
        "デッドリフト",
        "ストレートアームプルダウン",
        "バックエクステンション"
    ],

    "脚": [
        "スクワット",
        "フロントスクワット",
        "レッグプレス",
        "ブルガリアンスクワット",
        "ランジ",
        "レッグエクステンション",
        "レッグカール",
        "ルーマニアンデッドリフト",
        "ヒップスラスト",
        "カーフレイズ",
        "アダクション",
        "アブダクション"
    ],

    "肩": [
        "ショルダープレス",
        "ダンベルショルダープレス",
        "アーノルドプレス",
        "サイドレイズ",
        "フロントレイズ",
        "リアレイズ",
        "フェイスプル",
        "アップライトロー",
        "シュラッグ"
    ],

    "上腕二頭筋": [
        "バーベルカール",
        "ダンベルカール",
        "アームカール",
        "ハンマーカール",
        "インクラインダンベルカール",
        "プリーチャーカール",
        "ケーブルカール",
        "コンセントレーションカール"
    ],

    "上腕三頭筋": [
        "トライセプスプレスダウン",
        "ローププレスダウン",
        "フレンチプレス",
        "スカルクラッシャー",
        "ナローベンチプレス",
        "オーバーヘッドエクステンション",
        "キックバック",
        "ディップス"
    ],

    "腹筋": [
        "クランチ",
        "シットアップ",
        "レッグレイズ",
        "ハンギングレッグレイズ",
        "アブローラー",
        "プランク",
        "サイドプランク",
        "ケーブルクランチ",
        "ロシアンツイスト"
    ],

    "有酸素運動": [
        "ウォーキング",
        "ランニング",
        "エアロバイク",
        "クロストレーナー",
        "ステアクライマー",
        "ローイングマシン",
        "縄跳び"
    ]
}


# --------------------------------
# 基本情報
# --------------------------------
st.subheader("1．基本情報")

body_weight = st.number_input(
    "現在の体重（kg）",
    min_value=30.0,
    max_value=200.0,
    value=65.0,
    step=0.1
)

training_date = st.date_input(
    "トレーニング日",
    value=date.today()
)


# --------------------------------
# 種目選択
# --------------------------------
st.subheader("2．種目を選択")

body_part = st.selectbox(
    "鍛える部位",
    list(exercise_list.keys())
)

exercise = st.selectbox(
    "種目",
    exercise_list[body_part]
)

custom_exercise = st.text_input(
    "一覧にない種目はここに入力してください"
)

if custom_exercise.strip():
    selected_exercise = custom_exercise.strip()
else:
    selected_exercise = exercise


# --------------------------------
# 前回記録
# --------------------------------
st.subheader("3．前回の記録")

last_record = get_last_record(selected_exercise)

if last_record:
    (
        last_date,
        old_training_weight,
        last_set_count,
        last_reps,
        last_minutes,
        last_intensity,
        last_calories,
        last_set_weights
    ) = last_record

    last_reps_list = last_reps.split(",")

    # 以前の記録にセット別重量がない場合
    if last_set_weights:
        last_weights_list = last_set_weights.split(",")
    else:
        last_weights_list = [
            str(old_training_weight)
        ] * last_set_count

    st.info(f"{selected_exercise}の前回記録です")

    st.write(f"日付：{last_date}")
    st.write(f"セット数：{last_set_count}セット")
    st.write(f"運動時間：{last_minutes}分")
    st.write(f"運動強度：{last_intensity}")
    st.write(f"推定消費：{last_calories:.1f}kcal")

    st.markdown("#### セット別の記録")

    for index in range(last_set_count):
        weight_value = last_weights_list[index]
        reps_value = last_reps_list[index]

        st.write(
            f"{index + 1}セット目："
            f"{float(weight_value):.1f}kg × {reps_value}回"
        )

else:
    st.warning(
        f"{selected_exercise}の過去記録はまだありません"
    )


# --------------------------------
# 今回の記録
# --------------------------------
st.subheader("4．今回の記録")

set_count = st.selectbox(
    "セット数",
    [1, 2, 3, 4, 5, 6, 7, 8]
)

set_weights = []
reps_list = []

st.markdown("#### 各セットの重量と回数")

for set_number in range(1, set_count + 1):
    col1, col2 = st.columns(2)

    with col1:
        set_weight = st.number_input(
            f"{set_number}セット目の重量（kg）",
            min_value=0.0,
            max_value=500.0,
            value=20.0,
            step=0.5,
            key=f"weight_{selected_exercise}_{set_number}"
        )

    with col2:
        reps = st.number_input(
            f"{set_number}セット目の回数",
            min_value=0,
            max_value=100,
            value=10,
            step=1,
            key=f"reps_{selected_exercise}_{set_number}"
        )

    set_weights.append(set_weight)
    reps_list.append(reps)


minutes = st.number_input(
    "この種目にかかった時間（分）",
    min_value=1,
    max_value=180,
    value=10,
    step=1
)

intensity = st.selectbox(
    "運動強度",
    ["軽い", "普通", "高い"]
)


# --------------------------------
# カロリー計算
# --------------------------------
if intensity == "軽い":
    met = 3.0
elif intensity == "普通":
    met = 3.5
else:
    met = 6.0

calories = met * body_weight * (minutes / 60)

total_reps = sum(reps_list)

# 各セットの「重量×回数」を合計
total_volume = sum(
    weight * reps
    for weight, reps in zip(set_weights, reps_list)
)


# --------------------------------
# 今回の集計
# --------------------------------
st.subheader("5．今回の集計")

col1, col2, col3 = st.columns(3)

col1.metric(
    "合計回数",
    f"{total_reps}回"
)

col2.metric(
    "総負荷量",
    f"{total_volume:.1f}kg"
)

col3.metric(
    "推定消費",
    f"{calories:.1f}kcal"
)

st.markdown("#### 入力した内容")

for index, (weight, reps) in enumerate(
    zip(set_weights, reps_list),
    start=1
):
    st.write(
        f"{index}セット目："
        f"{weight:.1f}kg × {reps}回"
    )

st.caption(
    "総負荷量は、各セットの「重量×回数」を合計した値です。"
)


# --------------------------------
# 保存
# --------------------------------
if st.button(
    "記録を保存する",
    type="primary",
    use_container_width=True
):
    if total_reps == 0:
        st.error("回数を1回以上入力してください")

    elif not selected_exercise:
        st.error("種目を選択または入力してください")

    else:
        save_record(
            training_date=training_date,
            body_part=body_part,
            exercise=selected_exercise,
            set_weights=set_weights,
            reps=reps_list,
            minutes=minutes,
            intensity=intensity,
            calories=calories
        )

        st.success(
            f"{selected_exercise}の記録を保存しました。"
        )

        st.rerun()


# --------------------------------
# 保存済み記録一覧
# --------------------------------
st.divider()
st.subheader("保存済みの記録")

records = get_all_records()

if records:
    for record in records:
        (
            record_date,
            record_body_part,
            record_exercise,
            old_record_weight,
            record_sets,
            record_reps,
            record_minutes,
            record_calories,
            record_set_weights
        ) = record

        record_reps_list = record_reps.split(",")

        if record_set_weights:
            record_weights_list = record_set_weights.split(",")
        else:
            record_weights_list = [
                str(old_record_weight)
            ] * record_sets

        with st.expander(
            f"{record_date}　{record_exercise}　"
            f"{record_sets}セット"
        ):
            st.write(f"部位：{record_body_part}")
            st.write(f"運動時間：{record_minutes}分")
            st.write(
                f"推定消費：{record_calories:.1f}kcal"
            )

            st.markdown("#### セット別記録")

            record_total_volume = 0

            for index in range(record_sets):
                weight_value = float(
                    record_weights_list[index]
                )
                reps_value = int(
                    record_reps_list[index]
                )

                record_total_volume += (
                    weight_value * reps_value
                )

                st.write(
                    f"{index + 1}セット目："
                    f"{weight_value:.1f}kg × "
                    f"{reps_value}回"
                )

            st.write(
                f"総負荷量：{record_total_volume:.1f}kg"
            )

else:
    st.write("保存済みの記録はありません")