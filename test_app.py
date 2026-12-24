from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
import main
import workflow as w


class Demo(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(main,'DB',Path(tmp.name)/'test.db'))
        self.enterContext(patch.multiple(w,MODEL=None,EMBED=None))
        self.client = TestClient(main.app)

    def ask(self,q,role='AI Engineer'):
        return self.client.post('/api/ask',json=dict(question=q,role=role)).json()

    def test_budget(self):
        r = self.ask('What is my learning budget?')
        self.assertEqual(r['route'],['HR'])
        self.assertIn('20,000',r['answer'])

    def test_multi(self):
        r = self.ask('Recommend courses and explain the learning budget.')
        self.assertEqual(r['route'],['HR','Talent','Learning'])
        self.assertEqual(r['courses'],['rag','eval'])
        self.assertEqual(r['sources'][0][0],'H04')
        self.assertEqual(main.saved(),[])

    def test_home(self):
        self.assertIn('H03', self.ask('When can I work from home?')['answer'])

    def test_unknown(self):
        self.assertFalse(self.ask('What is the cafeteria menu?')['sources'])

    def test_role(self):
        self.assertEqual(self.ask('Courses for Backend Engineer')['courses'],['redis'])

    def test_plan(self):
        for _ in range(2):
            self.assertEqual(self.client.put('/api/plan/rag').json(),['rag'])
        self.assertEqual(self.client.get('/api/context').json()['saved'],['rag'])
        self.assertEqual(self.client.delete('/api/plan/rag').json(),[])
        self.assertEqual(self.client.put('/api/plan/fake').status_code,404)

    def test_invalid(self):
        for q,r in [(' ','AI Engineer'),('hello','bad'),('x'*801,'AI Engineer')]:
            self.assertEqual(self.client.post('/api/ask',json=dict(question=q,role=r)).status_code,422)

    def test_model(self):
        with patch.object(w,'MODEL','mock'), patch.object(w,'chat',side_effect=[
                '{"steps":["Learning"]}', 'Try retrieval.']):
            result = self.ask('What next?')
            self.assertEqual(result['answer'],'Try retrieval.')
            self.assertEqual(result['route'],['Talent','Learning'])

    def test_fallback(self):
        with patch.multiple(w,MODEL='mock',EMBED='mock'), patch.object(w,'ollama',side_effect=w.httpx.ConnectError('offline')):
            result = self.ask('annual leave')
            self.assertIn('H01',result['answer'])
            self.assertEqual(len(result['notes']),3)
