import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

const DESCRIPTION =
  '18 skills for Claude Code that take an AI system from a written claim to a measured, shippable result.';

export default defineConfig({
  site: 'https://neal006.github.io',
  base: '/ai-systems-engineer-skills',
  integrations: [
    starlight({
      title: 'AI Systems Engineer Skills',
      description: DESCRIPTION,
      social: [
        {
          icon: 'github',
          label: 'GitHub',
          href: 'https://github.com/Neal006/ai-systems-engineer-skills',
        },
      ],
      sidebar: [
        { label: 'Start', items: [{ autogenerate: { directory: 'docs' } }] },
        { label: 'Workflow', items: [{ autogenerate: { directory: 'workflow' } }] },
        { label: 'Skills', items: [{ autogenerate: { directory: 'skills' } }] },
        { label: 'Project', items: [{ autogenerate: { directory: 'project' } }] },
      ],
    }),
  ],
});
