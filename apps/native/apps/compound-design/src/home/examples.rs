//! Bundled examples. The shelf has no database side effects until a design is chosen.

use crate::theme::{Theme, ty};
use crate::widgets::{chip_shell, label};
use crate::{App, Screen};
use rune::{El, GridTrack, Icon, Tx, col, row};

// Tiny covers reflect the four documents without laying them out on every Home visit.
static DASHBOARD: Icon = Icon::svg("example/dashboard", r##"<svg viewBox="0 0 40 40">
  <rect width="40" height="40" rx="9" fill="#DEE7FF"/>
  <rect x="5" y="8" width="30" height="24" rx="3" fill="#fff"/>
  <path d="M9 13h9" stroke="#17243B" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M10 26v-5m5 5v-8m5 8v-5m5 5V16m5 10V13" stroke="#315BE3" stroke-width="3" stroke-linecap="round"/>
</svg>"##);
static MOBILE: Icon = Icon::svg("example/mobile", r##"<svg viewBox="0 0 40 40">
  <rect width="40" height="40" rx="9" fill="#F9CDE5"/>
  <rect x="11" y="4" width="18" height="32" rx="4" fill="#301944"/>
  <rect x="13" y="11" width="14" height="9" rx="2" fill="#F9CDE5"/>
  <path d="M19 7h2m-6 18h10m-10 4h6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>
</svg>"##);
static LANDING: Icon = Icon::svg("example/landing", r##"<svg viewBox="0 0 40 40">
  <rect width="40" height="40" rx="9" fill="#FFF1D9"/>
  <path d="M6 13h28v18H6z" fill="#ED482A"/>
  <path d="M6 13l14 11 14-11" stroke="#FFF1D9" stroke-width="2" fill="none"/>
  <path d="M16 8h8" stroke="#3A251B" stroke-width="2" stroke-linecap="round"/>
</svg>"##);
static ADMIN: Icon = Icon::svg("example/admin", r##"<svg viewBox="0 0 40 40">
  <rect width="40" height="40" rx="9" fill="#CBEEE2"/>
  <rect x="5" y="8" width="30" height="24" rx="3" fill="#fff"/>
  <path d="M8 8h5v24H8a3 3 0 0 1-3-3V11a3 3 0 0 1 3-3Z" fill="#103C39"/>
  <path d="M18 14h1m-1 6h1m-1 6h1" stroke="#107762" stroke-width="3" stroke-linecap="round"/>
  <path d="M24 14h6m-6 6h6m-6 6h4" stroke="#709F92" stroke-width="2" stroke-linecap="round"/>
</svg>"##);

#[derive(Clone, Copy)]
struct Example {
    key: &'static str,
    title: &'static str,
    cover: &'static Icon,
    html: &'static str,
}

fn examples() -> [Example; 4] {
    [
        Example { key: "home/example/dashboard", title: tr!("Sales dashboard"), cover: &DASHBOARD, html: include_str!("../../examples/dashboard.html") },
        Example { key: "home/example/mobile", title: tr!("Mobile wallet"), cover: &MOBILE, html: include_str!("../../examples/mobile.html") },
        Example { key: "home/example/landing", title: tr!("Product landing page"), cover: &LANDING, html: include_str!("../../examples/landing.html") },
        Example { key: "home/example/admin", title: tr!("Team management"), cover: &ADMIN, html: include_str!("../../examples/admin.html") },
    ]
}

fn open_copy(s: &mut App, tx: &mut Tx, example: Example) {
    // A delayed second press must never paste into the file the first press opened.
    let Screen::Home(home) = &s.screen else { return };
    let mut name = example.title.to_owned();
    let mut suffix = 2;
    while home.designs.iter().any(|d| d.name == name) {
        name = format!("{} {suffix}", example.title);
        suffix += 1;
    }
    s.create_named(&name);
    let Some(ed) = s.editor().filter(|e| e.created_here && e.revision() == 0 && e.doc.nodes.is_empty()) else { return };
    let id = ed.design.id.clone();
    let mut imported = false;
    s.with_editor(|e, db| {
        imported = e.paste_html(db, example.html);
        if imported {
            e.select(None);
            // Fit after the new tab has real viewport dimensions.
            e.fitted = false;
        }
    });
    if imported {
        crate::tabs::reveal_active(s, tx);
    } else {
        s.close_failed_import(&id, &name);
        s.show_error(tr!("The example could not be opened. Try again.").into());
    }
}

pub(super) fn shelf(t: &Theme, width: f32, empty: bool) -> El {
    let columns = if width >= 840. { 4 } else if width >= 420. { 2 } else { 1 };
    let heading = tr!("Start with an example");
    let title = label(heading, ty::MEDIUM, t.muted_fg).role("heading");
    let grid = col().w_full().grid_columns(&vec![GridTrack::new(0., 1.); columns]).gaps(10., 10.);
    col().key("home/examples").w(width).self_center().gap(10.).role("group").label(heading)
        .child(if empty { title.self_center() } else { title })
        .child(grid.children(examples().map(|example| {
            let button = row().key(example.key).min_w(0.).h(58.).px(10.).gap(10.).items_center()
                .radius(12.).continuous_corners();
            let hint = tr!("Create an editable copy of {{0}}", example.title);
            chip_shell(t, button, 12.).role("button").label(hint.clone()).help(hint).press_on_return()
                .child(rune::icon(example.cover, 38.).a11y_hidden())
                .child(label(example.title, ty::MEDIUM, t.ink).min_w(0.).grow(1.).truncate_fade())
                .on_press(move |s: &mut App, tx: &mut Tx| open_copy(s, tx, example))
        })))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn home_examples_create_independent_saved_layers_and_leave_previous_designs_intact() {
        let app = App::init_at(":memory:".into(), true);
        let mut rt = rune::Runtime::new(app, crate::view, (1100., 800.), rune::Env::default());
        rt.frame(0.);
        let mut copies = Vec::new();
        for example in examples().into_iter().chain([examples()[0]]) {
            rt.click(example.key);
            let editor = rt.state.editor().expect("opened example");
            assert!(editor.doc.nodes.len() > 8, "editable layers in {}", example.key);
            let id = editor.design.id.clone();
            assert!(!copies.contains(&id));
            let saved = rt.state.db.as_ref().expect("db").get(&id).expect("saved");
            assert_eq!(saved.document.nodes.len(), editor.doc.nodes.len());
            assert_eq!(saved.summary.revision, 1);
            copies.push(id);
            rt.state.go_home();
            rt.frame(0.1);
        }
        let db = rt.state.db.as_ref().expect("db");
        assert_eq!(db.project_heads().expect("library").len(), 5);
        let original = db.get(&copies[0]).expect("original");
        assert_eq!(original.summary.revision, 1);
        assert_ne!(original.summary.name, db.get(&copies[4]).expect("copy").summary.name);
    }

    #[test]
    fn a_second_press_cannot_modify_the_open_example() {
        let mut app = App::init_at(":memory:".into(), true);
        let mut tx = Tx::default();
        open_copy(&mut app, &mut tx, examples()[0]);
        let id = app.editor().expect("first").design.id.clone();
        open_copy(&mut app, &mut tx, examples()[1]);
        let editor = app.editor().expect("same document");
        assert_eq!(editor.design.id, id);
        assert_eq!(editor.revision(), 1);
        app.with_editor(|e, db| e.undo(db));
        assert!(app.editor().expect("empty").doc.nodes.is_empty());
        app.with_editor(|e, db| e.redo(db));
        assert!(!app.editor().expect("restored").doc.nodes.is_empty());
    }
}
