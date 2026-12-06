# StudyBuddy — Requirements Document

## 1. Customer Statement of Requirements

Students often struggle to organize their studying. Paper flashcards get lost, notes apps aren't built for quizzing, and there's no easy way to know which topics still need review before a test. **StudyBuddy** is a web application that lets students create digital flashcard decks for any class or subject, quiz themselves on those decks, and automatically track which cards they get right or wrong so they know exactly what to study next.

The goal of this first iteration (MVP) is a simple, working web app where a student can:
- Create an account and log in
- Build a flashcard deck and add cards to it
- Quiz themselves on a deck
- See which cards they consistently miss

This is not intended to compete with large commercial study platforms. The scope is intentionally small: one user type (students), one core workflow (create a deck → study it → track results), and a lightweight tech stack that is realistic for a single developer to build and maintain.

## 2. Requirements Specification

### 2.1 Functional Requirements

| ID | Requirement |
|----|-------------|
| FR-1 | The system shall allow a new user to create an account with a username and password. |
| FR-2 | The system shall allow a returning user to log in with their username and password. |
| FR-3 | The system shall allow a logged-in user to create a new flashcard deck with a name (e.g., "Biology Chapter 3"). |
| FR-4 | The system shall allow a user to add a flashcard (front/question and back/answer) to a deck. |
| FR-5 | The system shall allow a user to edit or delete an existing flashcard. |
| FR-6 | The system shall allow a user to delete an entire deck. |
| FR-7 | The system shall allow a user to enter "quiz mode" for a chosen deck, viewing one card at a time. |
| FR-8 | The system shall allow a user to reveal the answer side of a card during quiz mode. |
| FR-9 | The system shall allow a user to mark each card as "correct" or "incorrect" after reviewing it. |
| FR-10 | The system shall record, for each card, the number of times it has been answered correctly and incorrectly. |
| FR-11 | The system shall display a summary view showing which cards in a deck have the lowest accuracy, so the user can identify weak spots. |
| FR-12 | The system shall only show a user their own decks and cards, not other users' data. |

### 2.2 Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | **Usability** — A new user shall be able to create an account and their first flashcard deck within 2 minutes without instructions. |
| NFR-2 | **Performance** — Pages (deck list, quiz mode) shall load in under 2 seconds under normal use. |
| NFR-3 | **Security** — Passwords shall never be stored in plain text; they shall be hashed before being saved to the database. |
| NFR-4 | **Availability** — The application shall be accessible through any modern web browser (Chrome, Firefox, Safari, Edge) without requiring an install. |
| NFR-5 | **Reliability** — Flashcards and scores entered by a user shall persist between sessions (i.e., saved to the database, not lost on logout or refresh). |
| NFR-6 | **Maintainability** — Code shall be organized into clear, separated components (frontend, backend routes, database access) so features can be added later without rewriting the whole app. |
| NFR-7 | **Portability** — The database schema shall be simple enough to migrate from SQLite to a larger SQL database (e.g., PostgreSQL) if the app needs to scale in a future iteration. |

## 3. Data and Storage Blueprint

### 3.1 Data Input

All data in this first iteration is entered **manually through the web interface** — there is no file import or external data fetching in the MVP. Specifically:

- **Account data** is entered by the user through a sign-up form (username, password).
- **Deck and flashcard data** is entered manually by the user through "Add Deck" and "Add Card" forms in the UI.
- **Quiz results** are generated automatically by the system based on the user's in-app actions (clicking "Correct" or "Incorrect" during quiz mode) — the user doesn't type this data directly, but it originates from their interaction with the UI, not an external source.

*Stretch goal (future iteration, not in MVP scope):* allow a user to import a deck from a CSV file, so a teacher could upload a pre-made list of terms and definitions.

### 3.2 Database / Storage Solution

StudyBuddy will use a **SQL database — SQLite** for this iteration.

**Why SQLite:** It requires no separate server or hosting setup (it's a single file), which fits a solo student project and a class timeline. It still uses standard SQL, so the relational design and queries transfer directly to a larger system like PostgreSQL later, satisfying NFR-7.

**Planned schema:**

| Table | Key Columns |
|-------|-------------|
| `Users` | `user_id` (PK), `username`, `password_hash`, `created_at` |
| `Decks` | `deck_id` (PK), `user_id` (FK → Users), `deck_name`, `created_at` |
| `Cards` | `card_id` (PK), `deck_id` (FK → Decks), `front_text`, `back_text` |
| `Attempts` | `attempt_id` (PK), `card_id` (FK → Cards), `is_correct`, `attempted_at` |

This structure keeps each user's decks and cards linked back to their account (for FR-12), and the `Attempts` table is what powers the progress-tracking features (FR-10, FR-11) by logging every quiz answer as its own row.

## 4. Agile Product Backlog

Each user story below should also be logged as its own Issue in the GitHub repository's Issues tab.

| # | User Story | Maps to |
|---|------------|---------|
| 1 | As a new user, I want to create an account with a username and password, so that my flashcards are saved and private to me. | FR-1 |
| 2 | As a returning user, I want to log in to my account, so that I can access my saved decks. | FR-2 |
| 3 | As a student, I want to create a new flashcard deck and name it, so that I can organize cards by subject. | FR-3 |
| 4 | As a student, I want to add a flashcard with a question and answer to a deck, so that I can build up my study material. | FR-4 |
| 5 | As a student, I want to edit or delete a flashcard, so that I can fix mistakes or remove outdated cards. | FR-5 |
| 6 | As a student, I want to delete an entire deck, so that I can remove decks I no longer need. | FR-6 |
| 7 | As a student, I want to start a quiz using one of my decks, so that I can test myself on the material. | FR-7 |
| 8 | As a student, I want to flip a card to see the answer during a quiz, so that I can check if I was right. | FR-8 |
| 9 | As a student, I want to mark each card as correct or incorrect after reviewing it, so that the app can track my progress. | FR-9, FR-10 |
| 10 | As a student, I want to see which cards I get wrong the most, so that I know what to focus on before a test. | FR-11 |
| 11 | As a student, I want to see only my own decks and cards when I log in, so that my study material stays private. | FR-12 |
