//! View-only web links: a design marked public on the hosted web version. Only the read-only
//! viewer is reachable, never the loopback MCP server.

use serde_json::{Value, json};

use crate::tools::{Ctx, Out, ToolError, load, opt_str, str_arg};
use crate::web::device_id;

fn link(ctx: &Ctx<'_>, design: &str, host: &str) -> Result<String, ToolError> {
    let device = device_id(ctx.db).map_err(ToolError)?;
    Ok(format!("https://{host}/d/{device}/{design}"))
}

pub(crate) fn share(ctx: &Ctx<'_>, args: &Value) -> Out {
    share_at(ctx, args, compound_design_db::RELAY_HOST)
}

fn share_at(ctx: &Ctx<'_>, args: &Value, host: Option<&str>) -> Out {
    let design = str_arg(args, "designId")?;
    let (_, revision) = load(ctx.db, design)?;
    let Some(host) = host else {
        if ctx.db.live_design_revision(design)?.is_none() {
            return Err(ToolError("This design is archived, so it cannot be shared. Restore it first, then share again. Nothing was changed.".into()));
        }
        return Err(ToolError("Public links need a hosted relay. This library is local to this computer. Export a file instead. Nothing was changed.".into()));
    };
    let url = link(ctx, design, host)?;
    match ctx.db.set_public(design, true) {
        Ok(()) => {}
        Err(compound_design_db::DbError::NotFound { .. }) => {
            return Err(ToolError("This design is archived, so it cannot be shared. Restore it first, then share again. Nothing was changed.".into()));
        }
        Err(error) => return Err(error.into()),
    }
    Ok(json!({ "designId": design, "public": true, "url": url, "revision": revision, "localOnly": false }))
}

pub(crate) fn stop(ctx: &Ctx<'_>, args: &Value) -> Out {
    if args.get("confirmed").and_then(Value::as_bool) != Some(true) {
        return Err(ToolError("Stopping sharing ends public access to this design. Ask the user first, then pass confirmed: true. Nothing was changed.".into()));
    }
    let design = str_arg(args, "designId")?;
    load(ctx.db, design)?;
    ctx.db.set_public(design, false)?;
    Ok(json!({ "designId": design, "public": false, "stopped": true }))
}

pub(crate) fn list(ctx: &Ctx<'_>, args: &Value) -> Out {
    list_at(ctx, args, compound_design_db::RELAY_HOST)
}

fn list_at(ctx: &Ctx<'_>, args: &Value, host: Option<&str>) -> Out {
    if let Some(design) = opt_str(args, "designId") {
        load(ctx.db, design)?;
        let public = ctx.db.is_public(design)?;
        let url = host.filter(|_| public).map(|host| link(ctx, design, host)).transpose()?;
        return Ok(json!({ "designId": design, "public": public, "url": url }));
    }
    let mut shares = Vec::new();
    for design in ctx.db.public_designs()? {
        let name = ctx.db.get(&design).ok().map(|record| record.summary.name);
        let url = host.map(|host| link(ctx, &design, host)).transpose()?;
        shares.push(json!({ "designId": design, "name": name, "url": url }));
    }
    Ok(json!({ "shares": shares }))
}

#[cfg(test)]
mod tests;
