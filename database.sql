-- ============================================================
--  STICKER SITE — DATABASE SETUP
--  Run this file once in phpMyAdmin or MySQL command line.
--  It creates the database, all tables, and adds sample data.
-- ============================================================


-- Step 1: Create the database (if it doesn't exist yet)
CREATE DATABASE IF NOT EXISTS sticker_site;

-- Step 2: Tell MySQL to use this database for everything below
USE sticker_site;


-- ============================================================
--  TABLE: categories
--  Stores sticker categories like "Anime", "Gaming", etc.
--  Each sticker belongs to ONE category.
-- ============================================================
CREATE TABLE IF NOT EXISTS categories (
    id   INT AUTO_INCREMENT PRIMARY KEY,  -- unique ID, auto-increases
    name VARCHAR(100) NOT NULL            -- category name, required
);


-- ============================================================
--  TABLE: stickers
--  The main table. Each row = one sticker.
--  category_id links back to the categories table (foreign key).
-- ============================================================
CREATE TABLE IF NOT EXISTS stickers (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,          -- sticker name
    description TEXT,                           -- longer description
    image_url   VARCHAR(500),                   -- path to the image file
    category_id INT,                            -- which category it belongs to
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- auto-set on insert

    -- Foreign key: category_id must match a real id in the categories table
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);


-- ============================================================
--  TABLE: tags
--  Short keyword labels like "cute", "kawaii", "minimal".
--  A sticker can have MANY tags, so we need a separate table.
-- ============================================================
CREATE TABLE IF NOT EXISTS tags (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    tag_name VARCHAR(100) NOT NULL UNIQUE  -- UNIQUE = no duplicate tags
);


-- ============================================================
--  TABLE: sticker_tags  (the "bridge" table)
--  This handles the many-to-many relationship:
--    one sticker → many tags
--    one tag → many stickers
--  Each row just says "sticker X has tag Y".
-- ============================================================
CREATE TABLE IF NOT EXISTS sticker_tags (
    sticker_id INT NOT NULL,
    tag_id     INT NOT NULL,

    -- Together these two columns form the primary key (no duplicates)
    PRIMARY KEY (sticker_id, tag_id),

    FOREIGN KEY (sticker_id) REFERENCES stickers(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)     REFERENCES tags(id)     ON DELETE CASCADE
);


-- ============================================================
--  SEED DATA — Sample categories
-- ============================================================
INSERT INTO categories (name) VALUES
    ('Anime'),
    ('Gaming'),
    ('Cute'),
    ('Motivational'),
    ('Meme'),
    ('Nature'),
    ('Aesthetic');


-- ============================================================
--  SEED DATA — Sample stickers
--  image_url uses a placeholder service so the site looks real
--  before you add your own images.
-- ============================================================
INSERT INTO stickers (title, description, image_url, category_id) VALUES
    ('Kawaii Cat',       'A super cute cartoon cat with big eyes.',          'https://placehold.co/300x300/FFB7C5/333?text=Kawaii+Cat',    3),
    ('Pixel Sword',      'Classic 8-bit style sword from a fantasy RPG.',   'https://placehold.co/300x300/A8D8EA/333?text=Pixel+Sword',   2),
    ('Cherry Blossom',   'Soft pink cherry blossom branch.',                'https://placehold.co/300x300/FFD6E0/333?text=Blossom',       6),
    ('Keep Going',       'Minimalist motivational text sticker.',           'https://placehold.co/300x300/D4F1F9/333?text=Keep+Going',    4),
    ('Neko Smile',       'Smiling anime cat girl face.',                    'https://placehold.co/300x300/E8D5F5/333?text=Neko+Smile',    1),
    ('Among Us Crewmate','The iconic red crewmate from Among Us.',          'https://placehold.co/300x300/FF6B6B/fff?text=Crewmate',      5),
    ('Lofi Girl',        'Chill anime study girl with headphones.',         'https://placehold.co/300x300/C9E4DE/333?text=Lofi+Girl',     1),
    ('Mushroom',         'Cute little forest mushroom.',                    'https://placehold.co/300x300/F9E4B7/333?text=Mushroom',      6),
    ('This is Fine',     'Dog sitting in flames. Classic meme.',            'https://placehold.co/300x300/FFD93D/333?text=This+is+Fine',  5),
    ('Pastel Star',      'Soft aesthetic pastel star shape.',               'https://placehold.co/300x300/EDE7F6/333?text=Pastel+Star',   7),
    ('Power Up',         'Green mushroom — extra life!',                    'https://placehold.co/300x300/B5EAD7/333?text=Power+Up',      2),
    ('You Got This',     'Bold encouraging text sticker.',                  'https://placehold.co/300x300/FFDAC1/333?text=You+Got+This',  4);


-- ============================================================
--  SEED DATA — Tags
-- ============================================================
INSERT INTO tags (tag_name) VALUES
    ('cute'), ('anime'), ('kawaii'), ('gaming'), ('pixel'),
    ('minimal'), ('motivational'), ('meme'), ('nature'),
    ('aesthetic'), ('lofi'), ('pastel'), ('funny');


-- ============================================================
--  SEED DATA — Connect stickers to their tags
--  Format: (sticker_id, tag_id)
-- ============================================================
INSERT INTO sticker_tags (sticker_id, tag_id) VALUES
    (1, 1), (1, 3),        -- Kawaii Cat → cute, kawaii
    (2, 4), (2, 5),        -- Pixel Sword → gaming, pixel
    (3, 9), (3, 12),       -- Cherry Blossom → nature, pastel
    (4, 6), (4, 7),        -- Keep Going → minimal, motivational
    (5, 2), (5, 1),        -- Neko Smile → anime, cute
    (6, 4), (6, 8),        -- Crewmate → gaming, meme
    (7, 2), (7, 11),       -- Lofi Girl → anime, lofi
    (8, 9), (8, 1),        -- Mushroom → nature, cute
    (9, 8), (9, 13),       -- This is Fine → meme, funny
    (10, 10), (10, 12),    -- Pastel Star → aesthetic, pastel
    (11, 4), (11, 5),      -- Power Up → gaming, pixel
    (12, 7), (12, 6);      -- You Got This → motivational, minimal
