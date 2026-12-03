import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Terms & Conditions",
  description: "Terms governing CompatFlow accounts, workspaces and software services.",
};

const contactEmail = "sarvasettyrevanth.66@gmail.com";
const operatorName = "Sarvasetty Revanth Kumar, individual proprietor trading as CompatFlow";
const grievanceContact = "Sarvasetty Revanth Kumar, Proprietor; Phone: +91 74164 76715";
const businessAddress = "9A-252, Kalyandurg, Anantapur, Andhra Pradesh, India - 515761";

export default function TermsPage() {
  return (
    <main id="main" className="legal-page">
      <div className="container legal-container">
        <header className="legal-hero">
          <span className="eyebrow">LEGAL / TERMS</span>
          <h1>Terms &amp; Conditions</h1>
          <p>These terms apply when you access the CompatFlow website, create an account, or use a demonstration.</p>
          <span className="legal-updated">Effective date: 22 November 2026</span>
        </header>
        <div className="legal-layout">
          <aside className="legal-aside">
            <span>ON THIS PAGE</span>
            <a href="#operator">Operator and acceptance</a><a href="#service">Service and accounts</a><a href="#access">Access</a><a href="#use">Acceptable use</a><a href="#customer-data">Customer data</a><a href="#ownership">Intellectual property</a><a href="#availability">Availability and liability</a><a href="#termination">Suspension and termination</a><a href="#grievance">Grievances and law</a>
          </aside>
          <article className="legal-content">
            <section id="operator"><h2>1. Operator and acceptance</h2><p>CompatFlow is operated by <strong>{operatorName}</strong> (“CompatFlow”, “we”, “us” or “our”). Principal business address: {businessAddress}. Contact: <a href={`mailto:${contactEmail}`}>{contactEmail}</a>.</p><p>By accessing or using CompatFlow, you agree to these terms and the <a href="/privacy">Privacy Policy</a>. If you use the service for an organization, you confirm that you are authorized to bind that organization. If you do not agree, do not use the service.</p></section>
            <section id="service"><h2>2. Service and accounts</h2><p>CompatFlow provides software tools for supplier and product catalog validation, data-quality review, imports, reports and related workflows. Product features are available to authenticated organization accounts without a paid subscription. Demonstration access may be subject to approval and technical limits.</p><p>You must provide accurate registration information, keep your credentials confidential and promptly notify us of suspected unauthorized access. An organization administrator is responsible for managing invitations, member access and permitted use within that organization. Each user must use their own account; sharing login credentials is not permitted.</p></section>
            <section id="access"><h2>3. Access</h2><p>CompatFlow does not require a paid subscription or recurring payment to use its product features. Access is provided through authenticated organization accounts and remains subject to account security, acceptable-use requirements, technical upload limits and service availability.</p></section>
            <section id="use"><h2>4. Acceptable use</h2><p>You must use CompatFlow lawfully and only for purposes for which you have authorization. You must not upload malware; attempt unauthorized access; interfere with service availability; reverse engineer or copy protected components except where law permits; bypass security or access controls; use the service to violate another person’s rights; or submit data that you are not entitled to process.</p><p>You must not use validation outputs as the sole basis for safety-critical, regulated, legal, medical or financial decisions. You are responsible for reviewing results and independently verifying product specifications, compatibility and regulatory requirements.</p></section>
            <section id="customer-data"><h2>5. Customer data and privacy</h2><p>You retain your rights in the files and business data you submit. You grant CompatFlow permission to host, process, transmit and display that data only as reasonably necessary to provide, secure and support the service. You are responsible for the accuracy, lawfulness and authorization of submitted data, including any personal information it contains.</p><p>We handle personal information as described in the <a href="/privacy">Privacy Policy</a>. You must not upload sensitive personal information, payment credentials or third-party confidential data unless you have a lawful basis and the upload is necessary for your use of the service.</p></section>
            <section id="ownership"><h2>6. Intellectual property</h2><p>CompatFlow and its licensors retain all rights in the software, brand, interface, documentation and underlying technology. Subject to these terms, we grant your organization a limited, non-exclusive, non-transferable right to use CompatFlow while your account is active. No ownership is transferred to you.</p></section>
            <section id="availability"><h2>7. Availability, warranties and liability</h2><p>We aim to keep the service available and secure but do not promise uninterrupted or error-free operation. Maintenance, third-party outages, network failures, security incidents or events outside our reasonable control may affect availability. We may change features to improve or protect the service.</p><p>To the extent permitted by law, the service is provided on an “as available” basis and we exclude implied warranties that may lawfully be excluded. CompatFlow is a decision-support and data-quality tool; you remain responsible for business decisions and for checking outputs. Nothing in these terms excludes liability that cannot legally be excluded, including applicable consumer rights or liability for fraud or wilful misconduct.</p><p>To the extent permitted by law, neither party is liable for indirect or consequential loss, loss of anticipated profit, or loss of business opportunity arising from use of the service. Any limitation does not apply where prohibited by applicable law.</p></section>
            <section id="termination"><h2>8. Suspension and termination</h2><p>We may restrict or suspend access for suspected fraud, security risk, unlawful use, material breach or a threat to the service or other users. Where reasonable, we will provide notice and an opportunity to resolve the issue. You may stop using the service and request account deletion through the available account settings. Certain security and legal records may need to be retained after deletion.</p></section>
            <section id="grievance"><h2>9. Grievance redressal, governing law and changes</h2><p>For support or complaints, contact <a href={`mailto:${contactEmail}`}>{contactEmail}</a>. Grievance contact: {grievanceContact}. Business address: {businessAddress}. Phone: <a href="tel:+917416476715">+91 74164 76715</a>. We aim to acknowledge grievances within 48 hours and resolve them within 30 days, subject to applicable law.</p><p>These terms are governed by the laws of India. Subject to mandatory consumer protections and the jurisdiction of competent courts, disputes will be subject to the courts having jurisdiction over the proprietor’s principal place of business in India. We may update these terms as the service changes; material changes will be communicated where required by law.</p></section>
          </article>
        </div>
      </div>
    </main>
  );
}
