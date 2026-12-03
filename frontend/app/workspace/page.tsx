"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { AuthRequired } from "@/components/auth-required";
import { useAuth } from "@/components/auth-provider";
import { ApiRequestError, apiRequest, getCurrentProfile } from "@/lib/auth-client";
import { BrandedLoading } from "@/components/branded-loading";

type Profile = {
  id: string; organization_id: string; email: string; role: string; is_active: boolean;
  is_platform_admin?: boolean;
};

function WorkspaceContent() {
  const { user, signOut } = useAuth();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [organizationName, setOrganizationName] = useState(user?.user_metadata?.organization_name || "");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [needsOrganization, setNeedsOrganization] = useState(false);

  const loadProfile = useCallback(async () => {
    setError("");
    setNeedsOrganization(false);
    try {
      const data = await getCurrentProfile<Profile>();
      setProfile(data);
    } catch (cause) {
      if (cause instanceof ApiRequestError && cause.status === 404 &&
          cause.message === "No CompatFlow organization is linked to this account yet.") {
        setNeedsOrganization(true);
        setProfile(null);
      } else {
        setError(cause instanceof Error ? cause.message : "Could not load your organization workspace.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void Promise.resolve().then(loadProfile); }, [loadProfile]);

  async function createOrganization(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (organizationName.trim().length < 2) {
      setError("Enter an organization name with at least 2 characters.");
      return;
    }
    setCreating(true);
    try {
      await apiRequest("/api/v1/auth/organization", {
        method: "POST",
        body: JSON.stringify({ name: organizationName.trim() }),
      });
      await loadProfile();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not create your organization.");
    } finally {
      setCreating(false);
    }
  }

  return (
    <main id="main" className="page workspace-page">
      <div className="container workspace-container">
        <header className="workspace-heading">
          <div><span className="eyebrow">YOUR ORGANIZATION</span><h1>Workspace</h1><p>Signed in as {user?.email || "your account"}.</p></div>
          <div className="workspace-actions">
            <Link className="button button-secondary" href="/settings">Profile settings</Link>
            <button className="button button-secondary" onClick={() => void signOut()}>Sign out</button>
          </div>
        </header>

        {loading && <BrandedLoading label="Loading your workspace" detail="Retrieving your organization profile and access." />}
        {!loading && needsOrganization && (
          <section className="panel settings-panel">
            <span className="eyebrow">ONE-TIME SETUP</span>
            <h2>Create your company workspace</h2>
            <p>Your account is authenticated, but it is not linked to an organization yet. Create your organization now. You will become its admin; you do not need an operator to provision it.</p>
            <form className="auth-form" onSubmit={createOrganization}>
              <label htmlFor="workspace-organization-name">Organization name</label>
              <input id="workspace-organization-name" minLength={2} maxLength={160} required value={organizationName} onChange={event => setOrganizationName(event.target.value)} placeholder="Your company name" />
              {error && <p className="auth-error" role="alert">{error}</p>}
              <button className="button auth-submit" disabled={creating}>{creating ? "Creating workspace…" : "Create organization workspace"}</button>
            </form>
            <p className="settings-description">Email verification is required. If your account has not been verified, confirm the email first and return here.</p>
          </section>
        )}
        {!loading && error && !needsOrganization && <div className="notice"><strong>Workspace could not be loaded.</strong><p>{error}</p><button className="button button-secondary" onClick={() => { setLoading(true); void loadProfile(); }}>Try again</button></div>}

        {!loading && profile && (
          <>
            <section className="panel workspace-profile">
              <div className="workspace-heading">
                <div><span className="eyebrow">ORGANIZATION ACCOUNT</span><h2>Organization overview</h2><p>Your organization manages its data and employee access.</p></div>
                <span className="pricing-status available">{profile.role}</span>
              </div>
              <dl>
                <div><dt>Organization ID</dt><dd>{profile.organization_id}</dd></div>
                <div><dt>Your account</dt><dd>{profile.email}</dd></div>
                <div><dt>Workspace access</dt><dd>{profile.is_active ? "Active" : "Inactive"}</dd></div>
              </dl>
            </section>

            <section className="pricing-grid" aria-label="Workspace areas">
              <article className="panel settings-panel"><span className="eyebrow">CATALOG OPERATIONS</span><h2>Catalog validation</h2><p>Run a validation preview with supported file formats and technical upload limits. Files are not saved or committed to the catalog in this workflow.</p><Link className="button button-secondary" href="/catalog/import">Open validation preview</Link></article>
              <article className="panel settings-panel"><span className="eyebrow">CONNECTED DATA</span><h2>Data sources</h2><p>Configure eligible REST API, SFTP and SQL Server source connections.</p><Link className="button button-secondary" href="/catalog/sources">Manage data sources</Link></article>
              {profile.role === "admin" && <article className="panel settings-panel"><span className="eyebrow">PEOPLE</span><h2>Team access</h2><p>Invite employees, review members and manage permitted access for this organization.</p><Link className="button button-secondary" href="/team">Manage team</Link></article>}
            </section>
          </>
        )}
      </div>
    </main>
  );
}

export default function WorkspacePage() {
  return <AuthRequired><WorkspaceContent /></AuthRequired>;
}
