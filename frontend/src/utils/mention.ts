export function applyMentionMarkup(message: string, applicants: {applicant_id: string; first_name: string; last_name: string;}[]): string {
  let processed = message;
  applicants.forEach(app => {
    const fullName = `@${app.first_name} ${app.last_name}`;
    const regex = new RegExp(fullName, 'g');
    processed = processed.replace(regex, `<span class="mention" data-id="${app.applicant_id}">${fullName}</span>`);
  });
  return processed;
}
