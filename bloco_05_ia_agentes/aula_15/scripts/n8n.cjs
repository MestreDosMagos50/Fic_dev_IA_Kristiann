// A aula usa as APIs da instalação local, fixada na versão 2.42.5.
const path = require('node:path');
const {createRequire} = require('node:module');
const req = createRequire(path.join(process.env.AULA15_N8N, 'package.json'));
req('reflect-metadata');
req('./dist/config');
req('./dist/zod-alias-support');
const {Container} = req('@n8n/di');
const get = (arquivo, classe) => Container.get(req(arquivo)[classe]);
async function iniciar() {
  const cmd = new (req('./dist/commands/execute').Execute)();
  cmd.needsTaskRunner = false;
  cmd.seedsInstanceIdentity = true;
  await cmd.moduleRegistry.loadModules();
  await cmd.init();
  await get("./dist/services/jwt.service", "JwtService").initialize(get("@n8n/db", "DeploymentKeyRepository"));
  await get("@n8n/db", "AuthRolesService").init();
  const owner = await get('./dist/services/ownership.service', 'OwnershipService').getInstanceOwner();
  const project = await get('@n8n/db', 'ProjectRepository').getPersonalProjectForUserOrFail(owner.id);
  return {cmd, owner, project};
}
module.exports = {req, get, iniciar};
