/**
 * Keeps a copy of phitskit.md in Google Drive, so that NotebookLM stays up to date.
 *
 * NotebookLM never reads a web address again after it is added, but it does sync files that
 * were added from Google Drive. This script copies the published file to Drive every hour.
 *
 * Set-up, once:
 *   1. Open https://script.google.com, make a new project and paste this file into it.
 *   2. Choose the function `setup`, press Run and allow access to your Drive.
 *   3. In NotebookLM choose Add source > Google Drive and pick phitskit.md.
 *
 * It only downloads the public file below and writes it as text into its own Drive file.
 */
const SOURCE_URL = 'https://raw.githubusercontent.com/rioAgustian/phitskit/ai-docs/phitskit.md';

function setup() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  updateFile();
  ScriptApp.newTrigger('updateFile').timeBased().everyHours(1).create();
}

function updateFile() {
  const text = UrlFetchApp.fetch(SOURCE_URL).getContentText('UTF-8');
  if (!text.startsWith('# phitskit ')) throw new Error('Unexpected content at ' + SOURCE_URL);

  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('fileId');
  if (!id) {
    const file = DriveApp.createFile('phitskit.md', text, 'text/markdown');
    props.setProperty('fileId', file.getId());
  } else {
    const file = DriveApp.getFileById(id);
    if (file.getBlob().getDataAsString('UTF-8') !== text) file.setContent(text);
  }
}
